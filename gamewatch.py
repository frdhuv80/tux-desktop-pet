"""Local screen-result watcher. Output is one JSON event per transition."""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import unicodedata

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / 'games.json').read_text(encoding='utf-8'))
PRIMARY = [lang for lang in CFG['languages'] if lang in ('eng', 'rus')]
EXTRA = [lang for lang in CFG['languages'] if lang not in PRIMARY]
CJK = re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
PUNCT = re.compile(r'[^\w]+', re.UNICODE)
FILL = re.compile(r'\b(?:[a-zа-я] ){3,}[a-zа-я]\b')
REPORTS = {}


def norm(text):
    text = unicodedata.normalize('NFKD', text.casefold().replace('ı', 'i'))
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = PUNCT.sub(' ', text.replace('_', ' ')).strip()
    return FILL.sub(lambda m: m[0].replace(' ', ''), text)


def load_results():
    results = {}
    for row in (ROOT / 'outcomes.txt').read_text(encoding='utf-8').splitlines():
        if row in ('[win]', '[loss]'):
            kind = row[1:-1]
        elif row:
            results[norm(row)] = kind
    return results


RESULTS = load_results()
DECORATION = re.compile(r'^(?:(?:match result|round result|результат матча|результат раунда|итог матча|результат|итог|result) )+')
# Strip score fields and XP rewards only at the end of an otherwise complete banner.
SCORE = re.compile(r' (?:\d+ \d+|\d+ (?:xp|exp|очков опыта|опыта)|score \d+(?: \d+)?|счет \d+ \d+)$')
RANK_PREFIX = re.compile(r'^(?:1 |1st )(?=victory royale$)')
INSTRUCTIONS = re.compile(r'^(?:how to|how do i|как получить|как сделать|до победы|до поражения|wins needed|wins required)(?: |$)')


def result_heading(line):
    head = SCORE.sub('', DECORATION.sub('', line)).strip()
    head = RANK_PREFIX.sub('', head)
    if head == 'victory royale 1':
        return 'win'
    return RESULTS.get(head, '')


def deletions(word):
    return {word[:i] + word[i+1:] for i in range(len(word))}


# A single lost/misread glyph is common in decorative HUD fonts. Index once.
FUZZY = {}
for phrase, category in RESULTS.items():
    if len(phrase) >= 8 and not CJK.search(phrase):
        for signature in deletions(phrase) | {phrase}:
            FUZZY.setdefault(signature, set()).add((category, phrase))


def near_headline(line):
    if not 7 <= len(line) <= 44:
        return ''
    for signature in deletions(line) | {line}:
        for kind, phrase in FUZZY.get(signature, ()):
            # A shared deletion may also mean a shifted letter, not a substitution.
            if (len(line) != len(phrase) and signature in (line, phrase)) or (len(line) == len(phrase) and sum(a != b for a, b in zip(line, phrase)) <= 1):
                return kind
    return ''


SPACED = {p.replace(' ', ''): kind for p, kind in RESULTS.items()}


def classify(text):
    lines = [norm(line) for line in text.splitlines() if line.strip()]
    approximate = ''
    for i, line in enumerate(lines):
        if len(line) > 150 or INSTRUCTIONS.match(line):
            continue
        result = result_heading(line) or SPACED.get(line.replace(' ', ''))
        if result:
            return result
        if i and not INSTRUCTIONS.match(lines[i-1]):
            result = result_heading(lines[i-1] + ' ' + line)
            if result:
                return result
        if not approximate:
            approximate = near_headline(line)
    return approximate


def run(args, **kwargs):
    return subprocess.run(args, capture_output=True, check=True, timeout=15,
                          env={**os.environ, 'OMP_THREAD_LIMIT': '1'}, **kwargs).stdout


def data_args():
    directory = os.environ.get('TUX_TESSDATA_DIR')
    return ['--tessdata-dir', directory] if directory else []


def languages():
    installed = set(run(['tesseract', *data_args(), '--list-langs']).decode().splitlines()[1:])
    requested = os.environ.get('TUX_OCR_LANGS', '+'.join(PRIMARY)).split('+')
    chosen = [lang for lang in requested if lang in installed]
    if not chosen and 'TUX_OCR_LANGS' not in os.environ:
        chosen = [lang for lang in EXTRA if lang in installed][:2]
    if not chosen:
        raise RuntimeError('Нет подходящих языков Tesseract / No matching Tesseract languages: ' + '+'.join(requested))
    primary = '+'.join(chosen)
    if 'TUX_OCR_LANGS' in os.environ:
        return [primary]
    others = [lang for lang in EXTRA
              if lang in installed and lang not in chosen]
    return [primary] + ['+'.join(others[i:i+2]) for i in range(0, len(others), 2)]


def ocr(image, langs):
    return run(['tesseract', 'stdin', 'stdout', *data_args(), '-l', langs, '--psm', '11'],
               input=image).decode(errors='replace')


def warn(key, error):
    now = time.monotonic()
    if now - REPORTS.get(key, -100) > 60:
        detail = getattr(error, 'stderr', None)
        if isinstance(detail, bytes):
            detail = detail.decode(errors='replace')
        print(f'TUX OCR [{key}]: {detail.strip() if detail else error}', file=sys.stderr, flush=True)
        REPORTS[key] = now


def outputs():
    return [m for m in json.loads(run(['hyprctl','-j','monitors']))
            if not m.get('disabled') and m.get('dpmsStatus') is not False]


def capture(monitor):
    name = monitor['name']
    # Keep small HUD labels legible, while bounding OCR work on large displays.
    size = max(monitor['width'], monitor['height'])
    scale = min(monitor.get('scale', 1), 2048 * monitor.get('scale', 1) / max(1, size))
    return run(['grim', '-o', name, '-s', str(round(scale, 4)), '-t', 'png', '-'])



class MonitorReader:
    def __init__(self, groups):
        self.groups = groups
        self.preferred = groups[0]
        self.next_group = 0
        self.edge = Edge()

    def scan(self, monitor):
        image = capture(monitor)
        primary, *others = self.groups
        attempts = [self.preferred, primary]
        if others:
            attempts.append(others[self.next_group % len(others)])
            self.next_group += 1
        for langs in dict.fromkeys(attempts):
            event = classify(ocr(image, langs))
            if event:
                self.preferred = langs
                return event
        self.preferred = primary
        return ''


class Edge:
    def __init__(self):
        self.current = ''
        self.misses = 0

    def update(self, event):
        if not event:
            self.misses += 1
            if self.misses >= 2:
                self.current = ''
            return False
        self.misses = 0
        changed = event != self.current
        self.current = event
        return changed


def emit(kind):
    print(json.dumps({'kind': kind}), flush=True)


def watch(langs):
    states = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        while True:
            try:
                monitors = outputs()
                states = {m['name']: states.get(m['name']) or MonitorReader(langs) for m in monitors}
                jobs = {pool.submit(states[m['name']].scan, m): m['name'] for m in monitors}
                for job in concurrent.futures.as_completed(jobs):
                    name = jobs[job]
                    try:
                        event = job.result()
                        if states[name].edge.update(event):
                            emit(event)
                    except (OSError, ValueError, subprocess.SubprocessError) as exc:
                        warn(name, exc)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                warn('Hyprland', exc)
            time.sleep(0.85)


def main():
    cli = argparse.ArgumentParser()
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--image', type=Path, help='Определить результат по снимку / Classify a screenshot')
    group.add_argument('--check', action='store_true', help='Проверить захват и OCR / Check live capture and OCR')
    cli.add_argument('text', nargs='*')
    args = cli.parse_args()
    if args.text:
        print(classify(' '.join(args.text)) or 'none')
        return
    if not args.check and not args.image and os.getenv('TUX_DEMO') == '1':
        time.sleep(1)
        emit('loss')
        time.sleep(6)
        emit('win')
        return
    langs = languages()
    if args.image:
        image = args.image.read_bytes()
        print(next((event for group in langs if (event := classify(ocr(image, group)))), 'none'))
    elif args.check:
        if not shutil.which('grim'):
            raise RuntimeError('grim не найден / grim not found')
        monitors = outputs()
        if not monitors:
            raise RuntimeError('Нет включённых мониторов Hyprland / No active Hyprland monitors')
        print('OCR:', ', '.join(langs))
        for monitor in monitors:
            result = MonitorReader(langs).scan(monitor)
            print(monitor['name'], '— захват и OCR работают / capture and OCR OK;', result or 'нет события / no event')
    else:
        watch(langs)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        warn('startup', exc)
        sys.exit(1)
