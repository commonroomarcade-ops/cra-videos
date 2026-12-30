"""costs.py STATE: save render history to costs.json.   costs.py: print this month's spend and the latest renders."""
import json,sys,time
RATE=(1.95+4*.0472+8*.008)/3600
if len(sys.argv)>1:
    log=json.load(open(sys.argv[1]))["log"]
    for x in log: x.setdefault("day","2026-12-29"); x.setdefault("mins",round(x["cost"]/RATE/60,1))
    json.dump(log,open("costs.json","w"),indent=0)
log=json.load(open("costs.json")); m=time.strftime("%Y-%m"); now=[x for x in log if x["day"].startswith(m)]
print(f"{m}: {len(now)} renders, ${sum(x['cost'] for x in now):.2f} of $30 free credit (estimate, video renders only)")
last={x["ep"]:x for x in log}
for e in sorted(last)[-9:]: print(e,last[e]["day"],f"{last[e]['mins']} min",f"${last[e]['cost']:.2f}")
