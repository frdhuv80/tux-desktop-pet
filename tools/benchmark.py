#!/usr/bin/env python3
"""Sample CPU and RSS of a user-supplied running Linux process tree."""
import argparse, os, time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('pid',type=int)
p.add_argument('--seconds',type=int,default=30)
a=p.parse_args()
if a.seconds<2 or a.seconds>600 or a.pid<1:p.error('seconds must be 2–600; pid must be positive')
hz=os.sysconf('SC_CLK_TCK')
def snapshot():
    rows={}
    for f in Path('/proc').glob('[0-9]*/stat'):
        try:
            s=f.read_text().rsplit(')',1)[1].split()
            pid=int(f.parent.name)
            rows[pid]=(int(s[1]),int(s[11])+int(s[12]),int(s[19]),int(s[21])*os.sysconf('SC_PAGE_SIZE'))
        except (OSError,ValueError,IndexError):pass
    descendants={a.pid}
    while True:
        new=descendants|{pid for pid,(ppid,*_) in rows.items() if ppid in descendants}
        if new==descendants:break
        descendants=new
    return {(pid,rows[pid][2]):(rows[pid][1],max(0,rows[pid][3])) for pid in descendants if pid in rows}
old=snapshot()
if not old:p.error('process not found')
total=0;peak=0;rss=[];start=time.monotonic()
for _ in range(a.seconds):
    time.sleep(1)
    new=snapshot()
    if not new:break
    total+=sum(max(0,v[0]-old[k][0]) for k,v in new.items() if k in old)
    current=sum(v[1] for v in new.values())/1048576
    peak=max(peak,current);rss.append(current);old=new
elapsed=time.monotonic()-start
if not rss:raise SystemExit('Process ended before sampling')
print(f'Elapsed {elapsed:.1f}s | sampled CPU {100*total/hz/elapsed:.2f}% of one core | mean RSS {sum(rss)/len(rss):.1f} MiB | peak sampled RSS {peak:.1f} MiB')
print('Short-lived child processes between samples may be missed; RSS sums may double-count shared pages.')
