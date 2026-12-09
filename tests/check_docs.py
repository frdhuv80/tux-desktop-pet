"""Check active documentation and render GFM locally in Chromium (not GitHub UI)."""
import html
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit, unquote
from cmarkgfm import github_flavored_markdown_to_html
from cmarkgfm.cmark import Options
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ["RUNNER_TEMP"])/"readme-preview"
OUT.mkdir(exist_ok=True)
REPO="trinadcatyi/tux-desktop-pet"
BASE="https://github.com/"+REPO
SHA="ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c"
def gh(path):
    return json.loads(subprocess.check_output(["gh","api",path],text=True))
releases={tag:gh("repos/"+REPO+"/releases/tags/"+tag) for tag in ("v1.3","v1.3.1")}
assets={tag:{a["name"]:a for a in r["assets"]} for tag,r in releases.items()}
assert assets["v1.3.1"]["tux-desktop-pet-v1.3.1.zip"]["digest"]=="sha256:"+SHA
assert gh("repos/"+REPO+"/releases/latest")["tag_name"]=="v1.3.1"
paths=[*ROOT.glob("*.md"),*ROOT.glob("docs/*.md"),ROOT/"docs/history/README.md",ROOT/"art/README.md",ROOT/".github/ISSUE_TEMPLATE/bug_report.md"]
pattern=re.compile(r'\]\(([^\s)]+)\)|(?:src|href)="([^"]+)"')
checked=set()
for path in paths:
    content=path.read_text()
    for match in pattern.finditer(content):
        link=html.unescape(match.group(1) or match.group(2))
        u=urlsplit(link)
        if u.scheme in ("http","https"):
            if link.startswith(BASE+"/releases/download/"):
                tag,name=unquote(u.path).split("/")[-2:]
                assert name in assets[tag],(path,link)
                checked.add(link)
            continue
        if not u.path or u.scheme:continue
        assert (path.parent/unquote(u.path)).exists(),(path,link)
        checked.add(str((path.parent/unquote(u.path)).resolve()))
print("PASS",len(checked),"distinct local paths/release asset links; exact VirusTotal archive SHA-256 matches")
en=(ROOT/"README.md").read_text();ru=(ROOT/"README.ru.md").read_text()
def commands(s):return re.findall(r"```bash\n([\s\S]*?)\n```",s)
assert commands(en)==commands(ru) and len(commands(en))==3
for s in (en,ru):
    assert s.count("<details>")==s.count("</details>")==2
    assert SHA in s and "0/64" in s
    assert all(name in s for name in ("Black Liquid Glass","OLED","Paper","Super + Alt + A","Super + Alt + B","Super + Alt + F"))
print("PASS bilingual install/update/uninstall commands and core controls")
# Fetch existing release preview PNGs only; never modify published assets.
for name in ("04-wardrobe.png","theme-dark.png","theme-oled.png","theme-light.png"):
    subprocess.run(["gh","release","download","v1.3","--repo",REPO,"--pattern",name,"--dir",str(OUT)],check=True)
css=(ROOT/"node_modules/github-markdown-css/github-markdown.css").read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for lang,s in (("en",en),("ru",ru)):
        body=github_flavored_markdown_to_html(s,options=Options.CMARK_OPT_UNSAFE)
        for name in ("04-wardrobe.png","theme-dark.png","theme-oled.png","theme-light.png"):
            body=body.replace(BASE+"/releases/download/v1.3/"+name,(OUT/name).as_uri())
        for name in ("tux.png","demo.gif","wardrobe.png"):
            body=body.replace('src="docs/media/'+name+'"','src="'+(ROOT/"docs/media"/name).as_uri()+'"')
        document='<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+css+'\nhtml{margin:0;background:#fff} @media(prefers-color-scheme:dark){html{background:#0d1117}} body{margin:0} .markdown-body{box-sizing:border-box;max-width:900px;margin:0 auto;padding:32px} @media(max-width:600px){.markdown-body{padding:16px}} </style></head><body class="markdown-body"><article>'+body+'</article></body></html>'
        p=OUT/(lang+".html");p.write_text(document)
        for mode in ("light","dark"):
            for width in (1024,390):
                page=browser.new_page(viewport={"width":width,"height":900},color_scheme=mode)
                page.goto(p.as_uri(),wait_until="domcontentloaded")
                page.locator("img").evaluate_all("(imgs) => Promise.all(imgs.map(i => i.decode().catch(()=>{})))")
                metrics=page.evaluate("""() => ({scroll:document.documentElement.scrollWidth, width:innerWidth, bad:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src), title:document.querySelector('h1').getBoundingClientRect().width})""")
                # A network-blocked badge is reported, not silently treated as rendered.
                local_bad=[u for u in metrics["bad"] if u.startswith("file:")]
                assert not local_bad,local_bad
                assert metrics["scroll"]<=width+1,(lang,mode,width,metrics)
                page.screenshot(path=str(OUT/f"{lang}-{mode}-{width}.png"),full_page=True,animations="disabled")
                print("RENDER",lang,mode,width,metrics)
                page.close()
    browser.close()
print("PASS 8 local Chromium layouts; no document horizontal overflow")
