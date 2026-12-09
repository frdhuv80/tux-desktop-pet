import copy, hashlib, pathlib, sys, zipfile
root=pathlib.Path(sys.argv[1])
old=root/'original.zip'
out=root/'tux-desktop-pet-v1.3.zip'
assert hashlib.file_digest(old.open('rb'),'sha256').hexdigest()=='a5479714838672681fc77a912e1a21c1eea07cf92d2d8c69f83c6368ecb265b5'
base='https://github.com/trinadcatyi/tux-desktop-pet'
q=chr(96)
def edit(text, old, new):
    assert text.count(old)==1, old
    return text.replace(old,new,1)
def patch(name, text):
    if name=='CHANGELOG.md':
        return edit(text,'## v1.3 — Massive Update (release candidate)','## v1.3 — Massive Update')
    if name=='README.md':
        text=edit(text,'> **Release candidate:** this package is based on the user-approved 1.6.3 development build. v1.3 is the intended public version. Until publication is verified, the Releases page is authoritative.',f'[Download v1.3]({base}/releases/tag/v1.3) · [Changelog](CHANGELOG.md)')
        text=edit(text,' (or use the matching candidate files)','')
        text=text.replace('tux-desktop-pet.zip','tux-desktop-pet-v1.3.zip')
        return edit(text,'**Source installation (once the complete v1.3 source tree is published):**','**Source installation:**')
    if name=='README.ru.md':
        text=edit(text,'> **Кандидат в релиз:** основан на одобренной пользователем сборке разработки 1.6.3. Планируемый публичный номер — v1.3. До подтверждения публикации актуальные релизы указаны на GitHub.',f'[Скачать v1.3]({base}/releases/tag/v1.3) · [История изменений](CHANGELOG.md)')
        text=edit(text,' (или используйте соответствующие файлы кандидата)','')
        text=text.replace('tux-desktop-pet.zip','tux-desktop-pet-v1.3.zip')
        return edit(text,'**Из исходников (после публикации полного дерева v1.3):**','**Из исходников:**')
    if name=='RELEASE_NOTES.md':
        text=edit(text,'> Release candidate prepared from the approved 1.6.3 development build. The proposed public version is v1.3. Publication and live compositor verification are still outstanding.','This release package preserves the approved Fit & Runtime development build. Live compositor verification remains outstanding.')
        for f in ('wardrobe.png','demo.gif'):
            text=edit(text,f'](docs/media/{f})',f']({base}/raw/refs/tags/v1.3/docs/media/{f})')
        text=text.replace('tux-desktop-pet.zip','tux-desktop-pet-v1.3.zip')
        for f in ('README.md','README.ru.md','ASSET_CREDITS.md'):
            text=text.replace(f']({f})',f']({base}/blob/v1.3/{f})')
        text=edit(text,f'or [Русский README]({base}/blob/v1.3/README.ru.md).',f'or [Русский README]({base}/blob/v1.3/README.ru.md).\n\n'+q*3+'bash\nsha256sum -c SHA256SUMS.txt\npython3 -m zipfile -e tux-desktop-pet-v1.3.zip tux-extracted\ncd tux-extracted/tux-desktop-pet\nbash install.sh\nbash ~/.local/share/tux-desktop-pet/start.sh\n'+q*3)
        text=edit(text,'- Review the actual test report accompanying this candidate before publication.',f'- See the [verification report]({base}/blob/v1.3/RELEASE_VERIFICATION.md) for test scope and remaining limitations.')
        text=edit(text,'The intended changelog comparison after v1.3 is published is '+q+'v1.2.1...v1.3'+q+'.',f'[Full changelog]({base}/compare/v1.2.1...v1.3).')
        return edit(text,'Это кандидат, а не подтверждённый опубликованный релиз. ','')
    if name=='RELEASE_VERIFICATION.md':
        return text+'\n## Publication packaging follow-up\n\nThe single-asset upload uses '+q+'tux-desktop-pet-v1.3.zip'+q+'. Only documentation was revised for the final asset name and release page. Previous remote observations above are historical. Publication requires a fresh CI run; a successful staging-only job does not constitute a release.\n'
    raise AssertionError(name)
expected={'CHANGELOG.md':'9b001e145e02dfbb1182387e8bb86631220395b6bb0be1fe206a1ea5e18d714f','README.md':'ab4a9f019f744b9571936d42000a2228c2fd594e5a9bd33019149fe3e04cdada','README.ru.md':'15dfc535d3183553b27e1a24084f7e4977ff9c9d7cee0bf5e197f03e829b3496','RELEASE_NOTES.md':'91b6759da416c32a3dcff6715c27a70d827cd5cebc61e47fa80b786a7f6919d0','RELEASE_VERIFICATION.md':'23cbf34dbd577410d9bd6ae8f7cbba6322bc44f3a64de5209d18a6ed020e2649'}
with zipfile.ZipFile(old) as a, zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as b:
    assert a.testzip() is None
    for i in a.infolist():
        data=a.read(i)
        name=i.filename.removeprefix('tux-desktop-pet/')
        if name in expected:
            data=patch(name,data.decode()).encode()
            assert hashlib.sha256(data).hexdigest()==expected[name], name
        info=copy.copy(i)
        info.external_attr=16 if i.is_dir() else (0x81ed0000 if name in ('install.sh','start.sh','uninstall.sh') else 0x1800000)
        b.writestr(info,data,compresslevel=6)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    files=sorted((i for i in z.infolist() if not i.is_dir()),key=lambda i:i.filename)
    assert len(files)==3883
    m=hashlib.sha256()
    for i in files:
        m.update(i.filename.encode()+bytes([0])+hashlib.sha256(z.read(i)).digest())
    assert m.hexdigest()=='407333c7b02b93c443f941c233e39c37e50e6e040c7af99e11f5f1a80e3e27f6',m.hexdigest()
digest=hashlib.file_digest(out.open('rb'),'sha256').hexdigest()
assert digest=='9c6ec98bcf739d4a1b5ae060debaaf26b04d3152b43b44e59112e5c6f3041a8c',digest
print('Verified exact release archive:',digest)
