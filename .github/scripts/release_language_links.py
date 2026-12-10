#!/usr/bin/env python3
"""Validate bilingual release navigation; optionally prepend links to release bodies.

Only PATCH /releases/{id} with a body field is used in sync mode.
Existing release assets and Git refs are never written.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit

REPO = "trinadcatyi/tux-desktop-pet"
ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = f"https://github.com/{REPO}"
API = f"repos/{REPO}"
DOC = "RELEASES.ru.md"

def api(path, data=None, pages=False):
    cmd = ["gh", "api", path]
    if pages:
        cmd += ["--paginate", "--slurp"]
    if data is not None:
        cmd += ["--method", "PATCH", "--input", "-"]
    result = subprocess.run(cmd, input=json.dumps(data, ensure_ascii=False) if data is not None else None,
                            text=True, encoding="utf-8", capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return json.loads(result.stdout)

def published():
    return [r for page in api(f"{API}/releases?per_page=100", pages=True)
            for r in page if not r["draft"]]

def anchor(tag):
    if not re.fullmatch(r"v[0-9][A-Za-z0-9.-]*", tag):
        raise ValueError(f"Unsupported tag format: {tag}")
    return "release-" + tag.replace(".", "-")

def prefix(r):
    return f"[English]({r['html_url']}) | [Русский]({SITE}/blob/main/{DOC}#{anchor(r['tag_name'])})"

def snapshot(releases):
    return {r["tag_name"]: {
        "release": {k: r.get(k) for k in ("id", "name", "tag_name", "target_commitish", "draft", "prerelease", "published_at", "immutable")},
        "ref": api(f"{API}/git/ref/tags/{quote(r['tag_name'], safe='')}")["object"],
        "assets": {str(a["id"]): {k: a.get(k) for k in ("name", "size", "digest", "browser_download_url", "download_count")}
                   for a in r["assets"]},
    } for r in releases}

def check_snapshot(before, after):
    assert before.keys() == after.keys(), "Release inventory changed"
    count = 0
    for tag, old in before.items():
        new = after[tag]
        assert old["release"] == new["release"], f"{tag}: release metadata changed"
        assert old["ref"] == new["ref"], f"{tag}: tag changed"
        assert old["assets"].keys() == new["assets"].keys(), f"{tag}: asset IDs changed"
        for aid, old_asset in old["assets"].items():
            new_asset = new["assets"][aid]
            assert new_asset["download_count"] >= old_asset["download_count"], f"{tag}: downloads decreased"
            assert {k:v for k,v in old_asset.items() if k != "download_count"} == {
                k:v for k,v in new_asset.items() if k != "download_count"}, f"{tag}: asset changed"
            count += 1
    return count

def check_doc(releases):
    doc = (ROOT / DOC).read_text(encoding="utf-8")
    matches = list(re.finditer(r'^<a name="(release-[a-zA-Z0-9-]+)"></a>\s*\n## (v[^\s]+) — ', doc, re.M))
    anchors = [m[1] for m in matches]
    assert len(anchors) == len(set(anchors)), "Duplicate section anchor"
    assert "## Оглавление" in doc
    sections = {m[2]:doc[m.start():matches[i+1].start() if i+1<len(matches) else len(doc)] for i,m in enumerate(matches)}
    assert len(sections) == len(matches), "Duplicate release section"
    toc = doc[:matches[0].start()]
    assert len(matches) >= len(releases)
    for m in matches:
        assert m[1] == anchor(m[2]), f"Wrong anchor for {m[2]}"
        assert toc.count(f"](#{m[1]})") == 1, f"Missing or duplicate TOC link for {m[2]}"
    published_order = [r["tag_name"] for r in releases]
    # Version order follows the published release list, except that new sections
    # may already be present in preparation for the next release.
    assert [m[2] for m in matches if m[2] in published_order] == published_order, "Published release order mismatch"
    for r in releases:
        tag = r["tag_name"]
        section = sections[tag]
        url = r["html_url"]
        assert f"[English]({url})" in section and f"[Все файлы релиза]({url})" in section, f"{tag}: missing return link"
        assets = {a["name"]:a["browser_download_url"] for a in r["assets"]}
        full = [u for n,u in assets.items() if n.endswith(".zip") and not n.endswith("-patch.zip")]
        assert len(full) == 1 and f"[Скачать сборку]({full[0]})" in section, f"{tag}: wrong ZIP"
        sums = [u for n,u in assets.items() if n.startswith("SHA256SUMS")]
        assert all(u in section for u in sums), f"{tag}: missing checksum"
        assert all(u in section for n,u in assets.items() if n.endswith("-patch.zip")), f"{tag}: missing patch"
        for link in re.findall(r"\]\((https://github\.com/[^)\s]+/releases/download/[^)\s]+)\)", section):
            assert link in assets.values(), f"{tag}: link does not match asset: {link}"
        assert "[К оглавлению](#оглавление)" in section
    for readme in ("README.md","README.ru.md"):
        assert f"]({DOC})" in (ROOT/readme).read_text(encoding="utf-8"), f"{readme}: history link missing"
    # Validate other link targets without downloading any release asset.
    # Historical links are read-only and checked through the GitHub API.
    verified=set()
    for link in re.findall(r"\]\(([^)\s]+)\)", doc):
        if link in verified:
            continue
        verified.add(link)
        if link.startswith("#"):
            assert link == "#оглавление" or link[1:] in anchors, f"Unknown anchor: {link}"
        elif not link.startswith("https://"):
            assert (ROOT / link.split("#",1)[0]).is_file(), f"Missing relative target: {link}"
        elif link.startswith(SITE+"/"):
            tail=link[len(SITE)+1:]
            if tail == "releases" or tail.startswith("releases/download/"):
                continue
            if tail.startswith("releases/tag/"):
                assert tail.split("/")[-1] in published_order, f"Unknown release: {link}"
            elif tail.startswith("blob/") or tail.startswith("raw/refs/tags/"):
                path=tail.removeprefix("blob/").removeprefix("raw/refs/tags/")
                ref, file=path.split("/",1)
                api(f"{API}/contents/{quote(file,safe='/')}?ref={quote(ref,safe='')}")
            elif tail.startswith("actions/runs/"):
                api(f"{API}/{tail}")
            elif tail.startswith("compare/"):
                api(f"{API}/{tail}")
            else:
                raise AssertionError(f"Unhandled project link: {link}")
        else:
            raise AssertionError(f"Unhandled external link: {link}")
    print(f"DOC_VERIFIED releases={len(releases)} anchors={len(anchors)} unique_links={len(verified)}", flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["verify","sync"])
    args=parser.parse_args()
    releases=published()
    check_doc(releases)
    before=snapshot(releases)
    expected={}
    updated=0
    protected=[]
    for r in releases:
        tag=r["tag_name"]
        body=r["body"] or ""
        line=prefix(r)
        expected[tag]=body
        if body.startswith(line+"\n") or body==line:
            print(f"LINK_OK {tag}", flush=True)
            continue
        if r.get("immutable"):
            protected.append(tag)
            print(f"PROTECTED {tag} immutable", flush=True)
            continue
        if args.mode=="verify":
            raise AssertionError(f"{tag}: missing language navigation")
        # Re-read the release so a concurrent edit is not silently discarded.
        current=api(f"{API}/releases/{r['id']}")
        assert (current["body"] or "")==body, f"{tag}: concurrent body edit; retry after review"
        desired=line+"\n\n"+body
        try:
            api(f"{API}/releases/{r['id']}", {"body":desired})
        except RuntimeError as exc:
            message=str(exc).lower()
            if any(s in message for s in ("immutable", "release is locked", "release is protected")):
                protected.append(tag)
                print(f"PROTECTED {tag}: {exc}", flush=True)
                continue
            raise
        expected[tag]=desired
        updated+=1
        print(f"LINK_UPDATED {tag}", flush=True)
    after=published()
    for r in after:
        assert (r["body"] or "")==expected[r["tag_name"]], f"{r['tag_name']}: release body differs from expected"
    count=check_snapshot(before,snapshot(after))
    check_doc(after)
    print(f"RELEASE_LANGUAGE_LINKS_VERIFIED translated={len(after)} updated={updated} protected={len(protected)} preserved_assets={count} preserved_tags={len(after)}", flush=True)

if __name__=="__main__":
    main()
