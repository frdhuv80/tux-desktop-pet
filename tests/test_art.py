from pathlib import Path
import struct
import zlib
names = 'glasses headphones hat cap scarf crown bowtie phone book laptop rain snow sun battery charge music'.split()
for name in names:
    p=Path('art')/(name+'.png')
    raw=p.read_bytes()
    assert raw[:8]==b'\x89PNG\r\n\x1a\n', p
    pos=8
    seen=[]
    while pos<len(raw):
        n=struct.unpack_from('>I',raw,pos)[0]
        kind=raw[pos+4:pos+8]
        payload=raw[pos+8:pos+8+n]
        assert pos+12+n<=len(raw), p
        assert zlib.crc32(kind+payload)==struct.unpack_from('>I',raw,pos+8+n)[0], p
        seen.append(kind)
        pos+=12+n
        if kind==b'IEND':break
    assert seen[0]==b'IHDR' and seen[-1]==b'IEND' and b'IDAT' in seen,p
    w,h=struct.unpack_from('>II',raw,16)
    assert w>0 and h>0,p
assert 'Microsoft' in Path('art/LICENSE').read_text()
print('OK: all 16 PNG names, dimensions and chunk CRCs; attribution present')
