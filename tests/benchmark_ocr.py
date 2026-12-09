"""Compare identical local classifier workloads against the preserved Git baseline."""
import sys,subprocess,time,statistics,types,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));import gamewatch as new
baseline=sys.argv[1] if len(sys.argv)>1 else 'backup/pre-glass-v15'
old=types.ModuleType('old_gamewatch');old.__file__=str(root/'gamewatch.py')
exec(compile(subprocess.check_output(['git','show',baseline+':gamewatch.py'],cwd=root,text=True),old.__file__,'exec'),old.__dict__)
workloads={'dictionary':list(new.RESULTS),'mixed HUD':['Match result\nVictory\nScore 12 8','Defeat\nRespawn in 5 seconds','health 85\narmor 20\nScore 2 1','Killed by Someone','How to win a game','Victory\nDefeat','Брошен игроком ROMBI352','unknown text\nmenu options']*250}
report={}
for name,rows in workloads.items():
    samples={}
    for label,mod in [('before',old),('after',new)]:
        timings=[]
        for _ in range(5):
            t=time.perf_counter();out=[mod.classify(s) for s in rows];timings.append((time.perf_counter()-t)*1000)
        samples[label]=round(statistics.median(timings),2)
    report[name]={'calls':len(rows),'before_ms':samples['before'],'after_ms':samples['after'],'change_pct':round(100*(samples['after']/samples['before']-1),1)}
print(json.dumps(report,indent=2))
