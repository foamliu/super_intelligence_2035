#!/usr/bin/env python3
"""Compute r15 vs r14 diff + per-shard breakdown for thermo_feedback_r15.md."""
import json, collections

def load(r):
    d={}
    for line in open(f"/nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r{r}.jsonl"):
        x=json.loads(line)
        d[x["task_id"]]=x
    return d

r14=load(14); r15=load(15)

def norm(t):
    return t if t.startswith("EDA-Eval-DesignFlow-") else "EDA-Eval-DesignFlow-"+t

r14n={norm(t):v for t,v in r14.items()}
r15n={norm(t):v for t,v in r15.items()}

common=set(r14n)&set(r15n)
new_err=[]; new_fail=[]; recov=[]
for t in sorted(common):
    a=r14n[t]; b=r15n[t]
    av=a.get("verdict",""); bv=b.get("verdict","")
    if av!="ERROR" and bv=="ERROR": new_err.append((t,a,b))
    elif av=="PASS" and bv in ("FAIL","ERROR"): new_fail.append((t,a,b))
    elif av in ("FAIL","ERROR") and bv=="PASS": recov.append((t,a,b))

print("==new ERROR:",len(new_err))
for t,a,b in new_err:
    print(" ",t,"| r14=",a.get("verdict"),"-> r15=",b.get("verdict"),"| reason=",b.get("reason"))
print("==new FAIL/ERR (r14 PASS -> r15 FAIL/ERROR):",len(new_fail))
for t,a,b in new_fail:
    print(" ",t,"| reason=",b.get("reason"))
print("==recovered:",len(recov))

spurious=[]
for t,v in r15n.items():
    rsn=(v.get("reason","") or "")
    if rsn=="False" or "no submit.zip" in rsn.lower():
        spurious.append(t)
print("==spurious:",len(spurious))

sh=collections.defaultdict(lambda:[0,0,0,0])
for t,v in r15n.items():
    s=v.get("shard","auto"); sh[s][0]+=1
    vv=v.get("verdict","")
    if vv=="PASS": sh[s][1]+=1
    elif vv=="FAIL": sh[s][2]+=1
    elif vv=="ERROR": sh[s][3]+=1
print("==per-shard:")
for s in sorted(sh):
    tot,p,f,e=sh[s]; dec=tot-e
    pa=(p/dec*100) if dec else 0
    print(f"  {s}: total={tot} PASS={p} FAIL={f} ERROR={e} decided={dec} Pass@1={pa:.2f}%")
