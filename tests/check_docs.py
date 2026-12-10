"""Check active documentation and render GFM locally in Chromium (not GitHub UI)."""
import base64
import html
import hashlib
import tempfile
import xml.etree.ElementTree as ET
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit, unquote
from cmarkgfm import github_flavored_markdown_to_html
from cmarkgfm.cmark import Options
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ["RUNNER_TEMP"])/"readme-preview"
OUT.mkdir(exist_ok=True)
REPO="trinadcatyi/tux-desktop-pet"
BASE="https://github.com/"+REPO
SHA="ff633f5a4873176f53de7f400a9350030527105459ba2d4b479dca286b797a7c"
def gh(path):
    return json.loads(subprocess.check_output(["gh","api",path],text=True))
pages=json.loads(subprocess.check_output(["gh","api","--paginate","--slurp","repos/"+REPO+"/releases?per_page=100"],text=True))
releases={r["tag_name"]:r for page in pages for r in page if not r["draft"]}
assets={tag:{a["name"]:a for a in r["assets"]} for tag,r in releases.items()}
assert assets["v1.3.1"]["tux-desktop-pet-v1.3.1.zip"]["digest"]=="sha256:"+SHA,"Historical art baseline changed"
latest=gh("repos/"+REPO+"/releases/latest")
tag=latest["tag_name"]
assert tag in releases and not latest["draft"] and not latest["prerelease"],latest
assert re.fullmatch(r"v[0-9]+(?:\.[0-9]+)+",tag),tag
full=[a for a in latest["assets"] if a["name"].endswith(".zip") and not a["name"].endswith("-patch.zip")]
assert len(full)==1,"Expected exactly one full ZIP for "+tag
archive=full[0]
zipname=archive["name"]
checksum=assets[tag].get("SHA256SUMS-full.txt") or assets[tag].get("SHA256SUMS.txt")
assert checksum,"Stable release has no published checksum"
digest=archive["digest"]
assert re.fullmatch(r"sha256:[0-9a-f]{64}",digest or ""),digest
with tempfile.TemporaryDirectory() as temporary:
    subprocess.run(["gh","release","download",tag,"--repo",REPO,"--pattern",checksum["name"],"--dir",temporary],check=True)
    raw=(Path(temporary)/checksum["name"]).read_bytes()
    assert "sha256:"+hashlib.sha256(raw).hexdigest()==checksum["digest"],"Checksum asset digest mismatch"
    rows=[line.split(maxsplit=1) for line in raw.decode().splitlines() if line.strip()]
    assert [row[0] for row in rows if len(row)==2 and row[1].lstrip("* ")==zipname]==[digest.split(":",1)[1]],"Published checksum does not match ZIP digest"
print("PASS latest stable",tag,zipname,digest)
paths=[*ROOT.glob("*.md"),*ROOT.glob("docs/*.md"),ROOT/"docs/history/README.md",ROOT/"art/README.md",ROOT/"docs/media/BRANDING.md",ROOT/".github/ISSUE_TEMPLATE/bug_report.md"]
pattern=re.compile(r'\]\(([^\s)]+)\)|(?:src|href)="([^"]+)"')
checked=set()
for path in paths:
    content=path.read_text()
    for match in pattern.finditer(content):
        link=html.unescape(match.group(1) or match.group(2))
        u=urlsplit(link)
        if u.scheme in ("http","https"):
            if link.startswith(BASE+"/releases/download/"):
                link_tag,name=unquote(u.path).split("/")[-2:]
                assert link_tag in assets and name in assets[link_tag],(path,link)
                checked.add(link)
            continue
        if not u.path or u.scheme:continue
        assert (path.parent/unquote(u.path)).exists(),(path,link)
        checked.add(str((path.parent/unquote(u.path)).resolve()))
print("PASS",len(checked),"distinct local paths/release asset links")
en=(ROOT/"README.md").read_text();ru=(ROOT/"README.ru.md").read_text()
def commands(s):return re.findall(r"```bash\n([\s\S]*?)\n```",s)
assert commands(en)==commands(ru) and len(commands(en))==3
for s in (en,ru):
    assert s.count("<details>")==s.count("</details>")==2
    assert re.search(r"^## (?:What's new in|Что нового в) "+re.escape(tag)+r" — .+$",s,re.M), "Stale release heading"
    assert f'<strong><a href="{archive["browser_download_url"]}">' in s,"Stale primary download"
    assert latest["html_url"] in s,"Missing latest release link"
    install=commands(s)[0]
    assert f'base="{BASE}/releases/download/{tag}"' in install,"Wrong installer base"
    assert f'curl -fL --retry 3 -O "$base/{zipname}"' in install,"Wrong ZIP download"
    assert f'curl -fL --retry 3 -O "$base/{checksum["name"]}"' in install,"Wrong checksum download"
    assert f'sha256sum -c {checksum["name"]}' in install,"Checksum verification missing"
    assert f'python3 -m zipfile -e {zipname} extracted' in install,"Wrong extraction target"
    subprocess.run(["bash","-n","-c",install],check=True)
    assert "](RELEASES.ru.md)" in s,"Missing Russian release history"
    vt=re.findall(r'<a href="https://www\.virustotal\.com/gui/file/([0-9a-f]{64})"',s)
    if vt:
        assert vt==[digest.split(":",1)[1]],"VirusTotal link is not for the latest ZIP"
    else:
        assert re.search(r'VirusTotal[^\n]*scan%20pending',s),"Missing or stale VirusTotal badge"
    assert all(name in s for name in ("Black Liquid Glass","OLED","Paper","Super + Alt + A","Super + Alt + B","Super + Alt + F"))
print("PASS bilingual install/update/uninstall commands and core controls")
def shared_badges(s):
    return [b for b in re.findall(r'<a href="([^"]+)"><img src="([^"]+)" alt="([^"]+)"></a>',s) if "VirusTotal" not in b[1]]
assert shared_badges(en)==shared_badges(ru),"Nonlocalized badges differ"
assert bool(re.search(r'https://www\.virustotal\.com/gui/file/',en))==bool(re.search(r'https://www\.virustotal\.com/gui/file/',ru))
guide=(ROOT/"docs/INSTALLATION.md").read_text()
assert commands(guide)[0]==commands(en)[0] and commands(guide).count(commands(en)[0])==2,"Installation guide differs from README"
print("PASS latest downloads, checksum asset, bilingual commands, localized VirusTotal and shared badges")
sprite=(ROOT/"frames/idle0.png").read_bytes()
media=ROOT/"docs/media"
svg_ns="{http://www.w3.org/2000/svg}"
for name,w,h in (("banner",1600,480),("social-preview",1280,640)):
    for source in ("","-source"):
        p=media/(name+source+".svg")
        assert p.stat().st_size<50000,p
        node=ET.parse(p).getroot()
        assert (node.attrib["width"],node.attrib["height"],node.attrib["viewBox"])==(str(w),str(h),f"0 0 {w} {h}")
        images=node.findall(".//"+svg_ns+"image")
        assert len(images)==1
        uri=images[0].attrib["{http://www.w3.org/1999/xlink}href"]
        assert uri.startswith("data:image/png;base64,") and base64.b64decode(uri.split(",",1)[1])==sprite
        assert not node.findall(".//"+svg_ns+"script")
        assert bool(node.findall(".//"+svg_ns+"text"))==bool(source)
        print("BRANDING",p.name,p.stat().st_size,"bytes",w,h)
demo_refs=[re.findall(r'<img src="docs/media/(demo(?:-v[0-9.]+)?\.gif)"',s) for s in (en,ru)]
assert len(demo_refs[0])==1 and demo_refs[0]==demo_refs[1],"README demo mismatch"
demo_name=demo_refs[0][0]
with Image.open(media/demo_name) as gif:
    assert gif.is_animated and gif.n_frames>1
    print("PASS original animated GIF",gif.size,gif.n_frames,"frames")
print("PASS vector branding dimensions, original embedded sprite, source and font-independent outlines")
# Fetch existing release preview PNGs only; never modify published assets.
for name in ("04-wardrobe.png","theme-dark.png","theme-oled.png","theme-light.png"):
    subprocess.run(["gh","release","download","v1.3","--repo",REPO,"--pattern",name,"--dir",str(OUT)],check=True)
css=(ROOT/"node_modules/github-markdown-css/github-markdown.css").read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for name,w,h in (("banner",1600,480),("social-preview",1280,640)):
        page=browser.new_page(viewport={"width":w,"height":h},device_scale_factor=1)
        page.goto((media/(name+".svg")).as_uri(),wait_until="load")
        page.locator("svg").screenshot(path=str(OUT/(name+".png")),omit_background=True)
        with Image.open(OUT/(name+".png")) as img:
            assert img.size==(w,h),(name,img.size)
        page.close()
    for lang,s in (("en",en),("ru",ru)):
        body=github_flavored_markdown_to_html(s,options=Options.CMARK_OPT_UNSAFE)
        for name in ("04-wardrobe.png","theme-dark.png","theme-oled.png","theme-light.png"):
            body=body.replace(BASE+"/releases/download/v1.3/"+name,(OUT/name).as_uri())
        for name in ("banner.svg",demo_name,"wardrobe.png"):
            body=body.replace('src="docs/media/'+name+'"','src="'+(ROOT/"docs/media"/name).as_uri()+'"')
        document='<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+css+'\nhtml{margin:0;background:#fff} @media(prefers-color-scheme:dark){html{background:#0d1117}} body{margin:0} .markdown-body{box-sizing:border-box;max-width:900px;margin:0 auto;padding:32px} @media(max-width:600px){.markdown-body{padding:16px}} </style></head><body class="markdown-body"><article>'+body+'</article></body></html>'
        p=OUT/(lang+".html");p.write_text(document)
        for mode in ("light","dark"):
            for width in (1024,390):
                page=browser.new_page(viewport={"width":width,"height":900},color_scheme=mode)
                page.goto(p.as_uri(),wait_until="domcontentloaded")
                page.locator("img").evaluate_all("(imgs) => Promise.all(imgs.map(i => i.decode().catch(()=>{})))")
                metrics=page.evaluate("""() => ({scroll:document.documentElement.scrollWidth, width:innerWidth, bad:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src), title:document.querySelector('h1').getBoundingClientRect().width, hero:[...document.querySelectorAll('img')].filter(i=>i.src.endsWith('/banner.svg')||/\/demo(?:-v[0-9.]+)?\.gif$/.test(i.src)).map(i=>{const r=i.getBoundingClientRect();return {width:r.width,height:r.height,center:r.left+r.width/2}})})""")
                # A network-blocked badge is reported, not silently treated as rendered.
                local_bad=[u for u in metrics["bad"] if u.startswith("file:")]
                assert not local_bad,local_bad
                assert metrics["scroll"]<=width+1,(lang,mode,width,metrics)
                assert len(metrics["hero"])==2 and all(abs(i["center"]-width/2)<=2 and i["width"]>0 and i["height"]>0 for i in metrics["hero"]),metrics
                page.screenshot(path=str(OUT/f"{lang}-{mode}-{width}.png"),full_page=True,animations="disabled")
                print("RENDER",lang,mode,width,metrics)
                page.close()
    browser.close()
print("PASS 8 local Chromium layouts; no document horizontal overflow")
