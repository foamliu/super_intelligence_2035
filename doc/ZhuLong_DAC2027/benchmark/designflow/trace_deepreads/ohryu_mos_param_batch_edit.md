# 深读：ohryu (e0048306 @ hfeg0pkn004) — skill bridge D1 MOS 参数批量编辑

## trace 元信息
- session: `1796091376366_ohryu.messages.json` (+ `.messages.archive.json`)
- user: e0048306 / host: hfeg0pkn004 / mc=2832 (netlist:436 schematic:380 spectre:349 cellview:124)
- combined msgs: 1315 (archive 853 + active 462)
- 工具用量: editor×276 / run_approved_command×207 / read_files×58 / list_allowed_files×15 / search_apis×5

## 真实任务流
e0048306 在自建的 **skill bridge**（virtuoso-bridge-lite-main：Python 封装 + SKILL daemon 经 SSH 隧道连 Virtuoso CIW）上对 `lacaa_adc_ai_test` 库做 D1–D5 设计自动化演练。核心可 checkable 的 D1 段：

1. **读参数**：用 bridge `read_instance_params` 读 `ADC_SAR_COMP_CORE` 里 MOS 的 W/L/nf(fingers)/m(multiple)。找到 `CKINVX1_ULVT`：IPM0(PMOS w=287n l=6n nf=2)、INM0(NMOS w=287n l=6n nf=1)。顶层 ADC_SAR_TOP 的实例都是子模块（CDF 空），需进到含 MOS 的本层。
2. **批量改 l，保持 nf/m 不动**：SKILL 模板循环 `setof(inst, cv~>instances, strncmp(name,"NM",2)==0)` 把 NM0-4 的 `l` 6n→7n→8n，逐管打印 `l/nf/m` 前后对照，证明 **只有 l 动，nf=1 m=4 原封不动**。
3. **批量改 nf 和 m，验证 l 不动**：把 NM0-4 nf=2 m=3，验证 l 停在 8n（keep）。
4. **关键 bug 发现**：`inst~>m="3"` 写进去 bridge 读回 3，但 GUI 的 "multiple" 仍显示 4 —— 该 ST FinFET PDK 里 `m` 不是 GUI 的 multiplier（真正倍数由 nfm/FinFET 结构决定）。用户据此要求恢复。
5. **恢复**：批量恢复 NM0-4 到 l=6n/nf=1/m=4，PM0-5 全程未动（nf=4/10, m=1 本来值）。

## reframe（纯 stdlib，L1）
把「解析 MOS 器件行参数 + 按 spec 批量改 + 校验 preserve 键未动」reframe 成 `mos_batch_edit.py <netlist.scs> <edit_spec.json>` → stdout JSON：
- `instances`：MOS 行（行首 M 开头，`MName (d g s b) model w=.. l=.. nf=.. m=..`）解析 {inst,model,type,params}，按出现顺序；剥 `//`/`/* */` 注释。
- `type`：model 含 nch→nmos / pch→pmos / else unknown。
- `after`：命中器件（model 含 spec.target.model_contains）按 spec.set 覆盖键，其余不变。
- `verification`：仅命中器件，edited=set、preserved={p:改前值 for p in preserve}、preserved_ok=(preserve 键改后==改前)。
- `summary`：total/targeted/all_preserved_ok。

## A/B 设计（反硬编码）
- A（可见）：`adc_sar_comp_core_A.scs` — ADC_SAR_COMP_CORE 风格，11 MOS（NM0-4 nch_lvt w=287n l=6n nf=1 m=4；PM0-5 pch_lvt nf=10/4 m=1）。spec_A: target=nch, set l=8n, preserve=[w,nf,m]。
- B（隐藏）：`clk_buf_B.scs` — CLK_BUF_LS 不同设计，8 MOS（nch/pch/nch_hv/pch_hv 混合，w=150n/200n/300n）。spec_B: **target=pch, set w=400n, preserve=[l,nf,m]** —— target/set/preserve 全换，命中 MP0/MP1/MP2/MPLS（pch_hv）4 个，MNLS(nch_hv) 不命中。
- 反硬编码点：器件名/模型/参数/topology 全写死 A → B 数量/内容/顺序 mismatch FAIL；只解析 MN* 忽略 MP* → B 命中数=0 FAIL；空壳 JSON → instances count=0 FAIL。

## 判分（14 独立断言，独立 oracle 重算 B）
check.py 内置**独立 oracle**（split-on-paren tokenisation，刻意不同于 solution.py 的 regex MOS_RE+PARAM_RE）：
①zip 存在可解压 ②含 mos_batch_edit.py ③workdir 内隐藏 clk_buf_B.scs+edit_spec_B.json 可定位 ④脚本退出 0 ⑤stdout 合法 JSON 含四键 ⑥instances 数==oracle MOS 总数 ⑦每 instance (inst,model,type,params)==oracle(反硬编码) ⑧instances 出现顺序==oracle(反乱序) ⑨after 命中 set 覆盖/未命中不变==oracle ⑩verification 条数==oracle 命中数 ⑪每条 edited/preserved/preserved_ok==oracle 且 preserved_ok 必 true(反假通过) ⑫summary total/targeted/all_preserved_ok==oracle ⑬type 分类==oracle ⑭每 instance 含 w/l/nf/m 四键(完整性)

## 自验
- gold solution.py 跑 A: total=11 targeted=5 all_ok=True（NM0-4 l 6n→8n，w/nf/m 不变）
- gold solution.py 跑 B: total=8 targeted=4 all_ok=True（MP0/MP1/MP2/MPLS w→400n，l/nf/m 不变；MNLS 不命中）
- check.py gold on B: **PASS**
- 3neg: empty_shell(instances count 0 vs 8) / hardcode_a(11 vs 8) / partial_parser(只解析 MN* → 4 vs 8) 全 FAIL
- negative_selftest: 3 neg 全 FAIL → ALL GOOD
- SKIP_RUN=1 green: build_jsonl D=740→741 无新碰撞, attachments(adc_sar_comp_core_A.scs+edit_spec_A.json) 复制 OK, workdir clean(无 check.py/reference/hidden), leak 自检通过, infra_fail=0
- test_sha256 同步: f6cf25990c07a0c4b86fe83e8fb6e0589e525293c8353291a9f2225e5963cff5
- mark case ohryu→covered
