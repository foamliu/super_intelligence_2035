#!/usr/bin/env python3
import sys, re, json
BENCH='/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark'
# load ledger slugs
exc=set()
for sh in ['A','B','C','D']:
    for line in open(f'{BENCH}/designflow/trace_ledger_{sh}.tsv'):
        p=line.split('\t')
        if len(p)<6: continue
        s=p[0].strip()
        if not s: continue
        slug=re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$','',s)
        exc.add(slug); exc.add(s)

raw=open('/home/app.e0031982/.local/share/opencode/tool-output/tool_239a3d9d0001sDUiYQHyeMWz5K').read()
obj=json.loads(raw)
content=obj['content']

d_kw=re.compile(r'netlist|waveview|analog|schematic|skill|cosmos|spiros|spectrum|cellview|dbget|dbopen|verilog|rtl|cdl|transistor|mixed',re.I)
rows=[]
for line in content.split('\n'):
    line=line.strip()
    if not line or '\t' not in line: continue
    parts=line.split('\t')
    if len(parts)<5: continue
    total,sf,user,host,m=parts[0],parts[1],parts[2],parts[3],parts[4]
    try: total=int(total)
    except: continue
    slug=re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$','',sf)
    if slug in exc or sf in exc: continue
    toks=m.split()
    counts={}
    i=0
    while i < len(toks)-1:
        if toks[i].isdigit():
            counts[toks[i+1]]=int(toks[i])
            i+=2
        else:
            i+=1
    tot=sum(counts.values())
    if tot==0: continue
    dc=sum(v for k,v in counts.items() if d_kw.search(k))
    ratio=dc/tot
    if ratio<0.6: continue
    if counts.get('calibre',0)/tot > 0.3: continue
    rows.append((total,ratio,sf,user,host,m))
rows.sort(key=lambda x:-x[0])
print(f"fresh D-pure live candidates: {len(rows)}",file=sys.stderr)
for total,ratio,sf,user,host,m in rows[:40]:
    print(f"{total}\t{ratio:.2f}\t{sf}\t{user}\t{host}\t{m}")
