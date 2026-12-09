"""Local screen-result watcher. Output is one JSON event per transition."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import unicodedata

ROOT = Path(__file__).resolve().parent
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'tux-desktop-pet'

def load_config(root=ROOT, config=CONFIG):
    merged = {'languages': ['eng', 'rus']}
    for path in (root / 'games.json.dist', root / 'games.json', config / 'games.json'):
        if not path.is_file():
            continue
        try:
            with path.open('rb') as f:
                raw=f.read(262145)
            if len(raw)>262144:raise ValueError('configuration too large')
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError('expected a JSON object')
        except (OSError, ValueError, RecursionError) as exc:
            print(f'TUX OCR: ignoring {path}: {exc}', file=sys.stderr)
            continue
        for key, value in data.items():
            if key == 'languages':
                if isinstance(value, list) and value and all(isinstance(v, str) and re.fullmatch(r'[a-zA-Z0-9_]+', v) for v in value):
                    merged[key] = list(dict.fromkeys(value))
                else:
                    print(f'TUX OCR: invalid languages in {path}; keeping defaults', file=sys.stderr)
            elif key == 'game_regions':
                if isinstance(value, dict):
                    merged[key] = {**merged.get(key, {}), **{k.strip().casefold(): v for k, v in value.items()}}
            elif key == 'game_window_classes':
                if isinstance(value, (list, dict)):
                    merged[key] = value
            else:
                merged[key] = value
    return merged

CFG = load_config()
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
    # Merge updated defaults with the user's saved custom phrases.
    for path in (ROOT / 'outcomes.txt.dist', ROOT / 'outcomes.txt', CONFIG / 'outcomes.txt'):
        if not path.is_file():
            continue
        kind = None
        try:
            rows = path.read_text(encoding='utf-8').splitlines()
        except (OSError, UnicodeError) as exc:
            print(f'TUX OCR: ignoring {path}: {exc}', file=sys.stderr)
            continue
        for row in rows:
            row = row.strip()
            if row in ('[win]', '[loss]'):
                kind = row[1:-1]
            elif row and kind:
                phrase = norm(row)
                if phrase:
                    results[phrase] = kind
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
    kinds = set()
    for signature in deletions(line) | {line}:
        for kind, phrase in FUZZY.get(signature, ()):
            # A shared deletion may also mean a shifted letter, not a substitution.
            if (len(line) != len(phrase) and signature in (line, phrase)) or (len(line) == len(phrase) and sum(a != b for a, b in zip(line, phrase)) <= 1):
                kinds.add(kind)
    return next(iter(kinds)) if len(kinds) == 1 else ''


SPACED = {p.replace(' ', ''): kind for p, kind in RESULTS.items()}


# Compile once. Match all dictionary phrases, longest first, on word boundaries.
EMBEDDED = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(p) for p in sorted(RESULTS, key=lambda p: (-len(p), p))) + r')(?!\w)')


def embedded_kinds(lines):
    return {RESULTS[m.group(0)] for line in lines if not INSTRUCTIONS.match(line)
            for m in EMBEDDED.finditer(line)}


def embedded_result(lines):
    kinds=embedded_kinds(lines)
    return next(iter(kinds)) if len(kinds)==1 else ''


def classify(text):
    # Strong contradictory headings must not trigger an arbitrary reaction.
    lines=[norm(line) for line in text[:65536].splitlines() if line.strip()][:512]
    exact=set()
    for i,line in enumerate(lines):
        if len(line)>150 or INSTRUCTIONS.match(line):continue
        result=result_heading(line) or SPACED.get(line.replace(' ',''))
        if result:exact.add(result)
        if i and not INSTRUCTIONS.match(lines[i-1]):
            result=result_heading(lines[i-1]+' '+line)
            if result:exact.add(result)
    if exact:return next(iter(exact)) if len(exact)==1 else ''
    embedded=embedded_kinds(lines)
    if embedded:return next(iter(embedded)) if len(embedded)==1 else ''
    approximate={candidate for line in lines if len(line)<=150 and not INSTRUCTIONS.match(line)
                 if (candidate:=near_headline(line))}
    return next(iter(approximate)) if len(approximate)==1 else ''


def run(args, **kwargs):
    # Reap the child even when Quickshell sends SIGTERM during capture/OCR.
    payload=kwargs.pop('input',None)
    with subprocess.Popen(args, stdin=subprocess.PIPE if payload is not None else subprocess.DEVNULL,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          env={**os.environ,'OMP_THREAD_LIMIT':'1'},**kwargs) as proc:
        try:
            stdout,stderr=proc.communicate(payload,timeout=15)
        except BaseException:
            proc.kill();proc.communicate();raise
        if proc.returncode:raise subprocess.CalledProcessError(proc.returncode,args,stdout,stderr)
        return stdout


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


# Match compositor application classes, not browser page titles.
DEFAULT_GAME_CLASSES = {
    'org.vinegarhq.sober', 'sober', 'roblox', 'robloxplayerbeta.exe',
    'minecraft', 'minecraft.exe', 'cs2', 'cs2.exe', 'dota2', 'dota2.exe',
    'org.prismlauncher.prismlauncher.game', 'net.minecraft.client.main.main',
    'csgo', 'csgo.exe', 'hl2', 'hl2.exe', 'tf2', 'tf_win64.exe',
    'dota 2', 'counter-strike 2', 'rocketleague', 'rocketleague.exe',
    'fortniteclient-win64-shipping.exe', 'fortnite',
    'overwatch', 'overwatch.exe', 'apex legends', 'r5apex.exe',
    'league of legends.exe', 'league of legends', 'valorant-win64-shipping.exe',
    'gta5.exe', 'gta5', 'gta5_enhanced.exe', 'rdr2.exe',
    'eldenring.exe', 'eldenring', 'darksoulsiii.exe', 'sekiro.exe',
    'terraria', 'terraria.exe', 'stardewvalley', 'stardew valley.exe',
    'com.terraria.terraria', 'com.valvesoftware.steamlink',
    'factorio', 'factorio.exe', 'rimworldlinux', 'rimworldwin64.exe',
    'hollow_knight', 'hollow_knight.exe', 'hades.exe', 'hades2.exe',
    'celeste', 'celeste.exe', 'dead cells', 'deadcells.exe',
    'osu!', 'osu!.exe', 'osu!lazer', 'osu', 'sh.ppy.osu',
    'org.supertuxkart.supertuxkart', 'supertuxkart', 'xonotic', 'xonotic-glx',
    'openarena', 'openra', '0ad', 'pyrogenesis', 'mindustry', 'mindustry.exe',
    'org.luanti.luanti', 'luanti', 'minetest', 'com.mojang.minecraft',
    'warframe.x64.exe', 'destiny2.exe', 'rainbowsix.exe', 'pubg.exe',
    'tslgame.exe', 'helldivers2.exe', 'palworld-win64-shipping.exe',
    'brawlhalla.exe', 'brawlhalla', 'war-thunder', 'aces.exe',
    'worldoftanks.exe', 'worldofwarships.exe', 'starcraft ii.exe',
    'sc2_x64.exe', 'diablo iv.exe', 'pathofexile_x64.exe',
    'cyberpunk2077.exe', 'baldursgate3.exe', 'bg3.exe', 'bg3_dx11.exe',
    'among us.exe', 'amongus', 'fallguys_client_game.exe',
    'geometrydash.exe', 'geometrydash', 'ultrakill.exe', 'ultrakill',
    'lethal company.exe', 'content warning.exe', 'phasmophobia.exe',
    'valheim', 'valheim.exe', 'rustclient.exe', 'theforest.exe',
    'satisfactory', 'factorygame-win64-shipping.exe',
}

def window_classes(active):
    return [str(active.get(key) or '').strip().casefold()
            for key in ('class', 'initialClass')]

def custom_classes():
    extra = CFG.get('game_window_classes', [])
    if not isinstance(extra, (list, dict)):
        return set()
    return {x.strip().casefold() for x in extra if isinstance(x, str) and x.strip()}

def is_game_window(active):
    allowed = DEFAULT_GAME_CLASSES | custom_classes()
    return any(cls in allowed or re.fullmatch(r'steam_app_\d+', cls)
               or re.fullmatch(r'minecraft(?:[ _.-].+)?', cls)
               for cls in window_classes(active))

def game_crop(active):
    # Explicit game_regions take precedence over the older list / optional mapping.
    regions = {}
    for mapping in (CFG.get('game_window_classes'), CFG.get('game_regions')):
        if isinstance(mapping, dict):
            regions.update({str(k).strip().casefold(): v for k, v in mapping.items()})
    for cls in window_classes(active):
        if cls in regions:
            return regions[cls]
    return None

def region_geometry(x, y, w, h, region=None):
    # Hyprland and grim use logical coordinates, including negative monitor offsets.
    # Bad user regions never stop the watcher: fall back to the whole game window.
    valid = (isinstance(region, (list, tuple)) and len(region) == 4
             and all(type(v) in (int, float) and 0 <= v <= 1 and math.isfinite(v)
                     for v in region))
    if valid:
        rx, ry, rw, rh = region
        if rw > 0 and rh > 0 and rx + rw <= 1 + 1e-9 and ry + rh <= 1 + 1e-9:
            left, top = math.floor(w * rx), math.floor(h * ry)
            right = min(w, math.ceil(w * (rx + rw) - 1e-9))
            bottom = min(h, math.ceil(h * (ry + rh) - 1e-9))
            if right > left and bottom > top:
                return f'{x+left},{y+top} {right-left}x{bottom-top}'
    return f'{x},{y} {w}x{h}'


def active_game():
    active = json.loads(run(['hyprctl', '-j', 'activewindow']))
    if not isinstance(active, dict) or not active.get('address') or not is_game_window(active):
        return None
    if active.get('mapped') is False or active.get('hidden') is True:
        return None
    at, size = active.get('at'), active.get('size')
    if not all(isinstance(pair, (list, tuple)) and len(pair) == 2
               and all(type(v) is int for v in pair) for pair in (at, size)):
        return None
    x, y = at
    w, h = size
    if w <= 0 or h <= 0 or w > 16384 or h > 16384 or w*h > 67000000:
        return None
    return active['address'], region_geometry(x, y, w, h, game_crop(active))


def capture(monitor):
    if monitor.get('game_region'):
        return run(['grim', '-g', monitor['game_region'], '-t', 'png', '-'])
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


class ReaderCache:
    """Keep edge state across short focus changes, bounded by time and count."""
    def __init__(self, groups, ttl=120, limit=32):
        self.groups, self.ttl, self.limit = groups, ttl, limit
        self.entries = {}

    def get(self, address, now):
        for key, (stamp, _) in list(self.entries.items()):
            if now - stamp > self.ttl:
                del self.entries[key]
        if address in self.entries:
            _, reader = self.entries.pop(address)
        else:
            reader = MonitorReader(self.groups)
        self.entries[address] = (now, reader)
        while len(self.entries) > self.limit:
            del self.entries[next(iter(self.entries))]
        return reader


def watch(langs):
    from life import load_settings
    cache = ReaderCache(langs)
    while True:
        try:
            if not load_settings()['ocr']:
                cache.entries.clear()
                time.sleep(0.85)
                continue
            focused = active_game()
            if focused:
                address, region = focused
                reader = cache.get(address, time.monotonic())
                event = reader.scan({'game_region': region})
                # Never emit stale OCR when the player has switched apps or moved the window.
                if load_settings()['ocr'] and active_game() == focused and reader.edge.update(event):
                    emit(event)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            warn('active game', exc)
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
        # Keep this one-shot demo worker alive until the pet shuts down.
        while True:time.sleep(60)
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
    # A normal exception unwinds run() and reaps its in-flight child.
    def terminate(signum,frame):raise SystemExit(0)
    signal.signal(signal.SIGTERM,terminate)
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        warn('startup', exc)
        sys.exit(1)
