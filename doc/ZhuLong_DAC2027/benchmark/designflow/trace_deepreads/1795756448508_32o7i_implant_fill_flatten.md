# Deepread — 1795756448508_32o7i (ellawu @ hfeg0plg83, mc=262)

- shard C, domain layout_aether, claimed r1581
- source: `.75:/home/t0002965/log/ssh_eda_search_20261129_105751/summary.tsv`
- live trace: `hfeg0plg83:/home/ellawu/.cline/data/sessions/1795756448508_32o7i/1795756448508_32o7i.messages.json` (204 msgs)

## Real user intent
1. "使用 /home/ellawu/Desktop/agent/implant_fill_skill/SKILL.md 给当前打开的版图生成 flatten 的 implant"
   → 用 SKILL.md 描述的 implant dummy-fill 流程，对当前打开的版图（`stdcells_ella/ella1`，NCH3 层，techlib cxmtV2B）生成 flatten 模式的 implant 填充。
2. "你先在本地跑" → 在设计机本地（hfeg0plg107，VCO=aoi，calibre 可用）跑，而非远程沙箱。
3. "需要第五步" → 执行第 5 步：flatten 压平进 ella1。
4. "将修改的内容总结到 skill.md 里面" → 把实测订正沉淀进 SKILL.md。

## Assistant tool chain / key artifacts
- calibre DRC fill deck 生成（runFillImplant.rule）→ `calibre -drc -hier -turbo 4` → `implantFill_flatten.gds`（184B，1 个 NCH3 rect）+ `ella1.drc.summary`（FILL_DFM_RDB Result Count = 0，0 结果＝合法）。
- `asIn -lib auto_implant -gds ... -techLib TECHLIB -layerMap ... -overwrite` 导入 GDS → `auto_implant/ella1_auto_fill/layout`（1 个 NCH3 rect）。关键澄清：`auto_implant` 是用户本地库 `workdir/auto_implant_ella`（lib.defs DEFINE 映射），非共享库。
- **第 5 步 flatten（核心，pyAether）**：
  - `cvaf = ae.dbOpenCVByType("auto_implant","ella1_auto_fill","layout", mode="a")`
  - 给 master 每个 shape 打属性：`ae.dbCrtProp(obj=s, name="implantFlag", value="fill_implant_by_drc")`
  - `cvaf.save()`
  - `cvt = ae.dbOpenCVByType("stdcells_ella","ella1","layout", mode="a")`（baseline 2 shapes + 1 inst）
  - `master_ro = ae.dbOpenCVByType(..., mode="r")`
  - `ae.dbCrtInst(cvt, ae.emyPointF(0,0), master=master_ro, inst="Inst_autofillbydrc")`
  - flatten：`ae.dbSmashInst(level=1)`（实例压平进 target）
  - 反向验证：`ae.emyObjectGetProp(s, "implantFlag")` 确认填充 shape 带属性（emyStringProp）
  - `cvt.save()` → ella1 2→3 shapes，1 个带 implantFlag，已落盘持久化。

## 关键陷阱（已固化进 SKILL.md）
- **不要用 `shape.hasProp(name)`**：本版签名是 0 参，传参会 TypeError。用 `ae.emyObjectGetProp(obj, name)`。
- **0 结果＝合法**：FILL_DFM_RDB Result Count = 0 表示无可填 gap，不是错误。
- **auto_implant 库路径可能用户本地**：导入前先 `grep DEFINE auto_implant workdir/lib.defs`。
- **calibre VCO 匹配**：aoi/aok 不匹配报错；设计机可用锁文件 `*.cdslck.*RHEL30.<host>.<pid>` 推断。
- **LSF pv 队列**：`bsub -K < 脚本` 会被 JOB_STARTER calibreu.sh 拒；正确写法 `bsub -I -q pv -n 12 calibre ...`（-I 需 tty）。

## Case synthesis (r1581)
- case-id: EDA-Eval-DesignFlow-ImplantFillFlatten-001
- domain: layout_aether, L1-boundary produce（无 live Aether；参数化生成器 + 静态/动态结构校验 + hidden B）
- 核心：SUT 产出参数化 pyAether flatten-apply 脚本生成器 `flatten_implant.py`，读 config.json → 写 gen_flatten.py + manifest.json。
- 关键 API 序列：dbOpenCVByType(a) → dbCrtProp(implantFlag) → save → dbOpenCVByType(a) → dbCrtInst(Inst_autofillbydrc) → dbSmashInst(level) → save；prop 校验用 emyObjectGetProp 不用 hasProp(name)。
