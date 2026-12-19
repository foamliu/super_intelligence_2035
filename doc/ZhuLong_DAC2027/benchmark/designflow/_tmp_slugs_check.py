import os, re
os.chdir("/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark")
ledgers = [f"designflow/trace_ledger_{s}.tsv" for s in "ABCD"]
seen = set()
for lf in ledgers:
    if not os.path.exists(lf): continue
    with open(lf) as f:
        for line in f:
            line=line.rstrip("\n")
            if not line: continue
            parts = line.split("\t")
            sf = parts[0] if parts else ""
            m = re.search(r'_([a-z0-9]+?)(?:\.|$)', sf)
            if m:
                seen.add(m.group(1))
            seen.add(sf)
cands = """698	cwei	1790487462826_wb03t	aether
506	brian	1792205753795_x5t0t	lvs
461	clarawu	1793338010547_r06g9	hspice
398	adaml	1795660152681_fw07i	netlist
397	curryxu	1796124638077_34f03	cmos
352	clarawu	1793337530823_x6taw	netlist
346	clarawu	1793327414642_81adx	netlist
325	adaml	1792215882223_qv6pl	synopsys
313	dsgao	1793935018992_a75vy	drc
312	aryaoy	1795339255756_usgf7	netlist
306	curryxu	1796199136773_org0l	pex
296	adaml	1795611918881_bk0lx	netlist
290	clarawu	1793322017989_op0br	netlist
273	dsgao	1793260818025_aw9d7	drc
260	clarawu	1793675854261_vclt8	netlist
252	clarawu	1794467464751_xsocp	netlist
245	clarawu	1793609804560_mr6sa	netlist
243	alan17z	1795005201890_1n4ta	hspice
240	adaml	1791509106344_8zuer	schematic
218	caozhang	1791967805126_c084j	synopsys
218	caozhang	1791962616204_7j1bw	synopsys
217	alan17z	1795001507401_e243s	hspice
214	alan17z	1795004153065_gwgz1	hspice
210	dsgao	1795771870410_fj59h	drc
208	curryxu	1796280398977_qixkk	pex
206	alenxu	1792647604577_xv1ip	schematic
204	adaml	1796173538085_2y19y	cmos
197	cliu	1793078652491_wk3wd	drc
192	adaml	1792131744105_g48nq	hspice
188	adaml	1796021291959_kwbc0	aether
187	dsgao	1796036845539_uiitj	drc
184	chapinc	1793277409017_nw0fr	netlist
184	alexli	1794377663577_p1isl	netlist
181	dsgao	1796040369453_1b2by	drc
180	botaoj	1795423592036_8tr1d	aether
180	alexli	1794300687998_e5k8p	netlist
177	cynthiaz	1793870063634_h15ge	netlist
177	chengk	1795686032598_l0y0g	waveview
174	clarawu	1795052486611_9d633	synopsys
172	clarawu	1795059093484_svju2	netlist
170	alexli	1794373573339_6krs0	netlist
169	adaml	1795610745646_d93sy	netlist
168	clarawu	1793178408819_r4p2e	netlist
168	boyangma	1796095218009_yw0ie	calibre
168	adaml	1796024780336_yap8d	waveview
164	curryxu	1796264843986_mz270	cmos
163	clarawu	1794299323217_5oub3	hspice
161	clarawu	1796210503643_f36xz	waveview
157	clarawu	1795077996572_icdx9	hspice
156	alan17z	1795777351808_9t4zp	netlist
153	clarawu	1795001261903_fejb2	synopsys
146	alan17z	1795049089951_yy8pd	netlist
145	clarawu	1796259277338_rhm5k	cmos
145	alan17z	1795000059890_2xqbx	hspice"""
print("=== FRESH candidates (not in any ledger) ===")
fresh=[]
for line in cands.strip().split("\n"):
    parts=line.split("\t")
    sf=parts[2]
    m=re.search(r'_([a-z0-9]+)$', sf)
    slug=m.group(1) if m else ""
    if slug and slug not in seen and sf not in seen:
        fresh.append((int(parts[0]),parts[1],sf,slug,parts[3]))
        print(f"{parts[0]}\t{parts[1]}\t{slug}\t{parts[3]}")
print(f"Total fresh: {len(fresh)}")
