import sys, re
SUM="/home/t0002965/log/ssh_eda_search_20261204_132326/summary.tsv"
DONE="/home/e0031982/dpuff_done_all.txt"
done=set()
try:
    for line in open(DONE):
        s=line.strip()
        m=re.search(r'\d{10,}_[0-9a-z]{3,8}', s)
        if m: done.add(m.group(0))
except Exception as e:
    sys.stderr.write("done load err: %s\n"%e)

def kwcounts(field):
    d={}
    for tok in field.split(';'):
        tok=tok.strip()
        if not tok: continue
        if ':' in tok:
            k,v=tok.rsplit(':',1)
            try: d[k.strip().lower()]=int(v)
            except: pass
    return d

cands=[]
hdr=True
for line in open(SUM):
    if hdr: hdr=False; continue
    f=line.rstrip('\n').split('\t')
    if len(f)<7: continue
    ip,host,user,sf,mc,kw,tools=f[0],f[1],f[2],f[3],f[4],f[5],f[6]
    try: mci=int(mc)
    except: mci=0
    m=re.search(r'(\d{10,}_[0-9a-z]{3,8})', sf)
    if not m: continue
    slug=m.group(1)
    if slug in done: continue
    k=kwcounts(kw)
    net=k.get('netlist',0); ana=k.get('analog',0); wv=k.get('waveview',0)+k.get('cosmos',0)+k.get('waveform',0)
    sch=k.get('schematic',0); skill=k.get('skill',0); cosmos=k.get('cosmos',0)
    spiro=k.get('spiros',0)+k.get('spectrum',0)
    d_score=net+ana+wv+sch+skill+spiro
    drc=k.get('drc',0); lvs=k.get('lvs',0); calibre=k.get('calibre',0)
    aether=k.get('aether',0); pyaeth=k.get('pyaether',0)+k.get('pyaether',0)
    cmos=k.get('cmos',0); virt=k.get('virtuoso',0)
    c_score=drc+lvs+calibre+aether+pyaeth+cmos+virt
    verilog=k.get('verilog',0)
    if d_score<20: continue
    if c_score>d_score: continue
    if verilog>net*0.8 and verilog>30: continue  # verilog-dominant not netlist
    if mci<15: continue
    cands.append((mci,d_score,c_score,slug,user,host,kw))

cands.sort(key=lambda x:(-x[0],-x[1]))
out=open("/home/e0031982/dpuff_fresh_r2159.tsv","w")
out.write("mc\td_score\tc_score\tslug\tuser\thost\tkeywords\n")
for c in cands:
    out.write("%d\t%d\t%d\t%s\t%s\t%s\t%s\n"%c)
out.close()
print("FRESH=%d"%len(cands))
for c in cands[:25]:
    print("%d\t%d\t%d\t%s\t%s\t%s\t%s"%c)
