# Deepread: uq07f — Verilog 电源地轨 vssz 语义审计脚本

- session: 1792724382541_uq07f (wellesc @ hfeg0pkn004, mc=197, verification)
- trace: 659KB / 165 msgs, agent=cline, verilog_lib_trans_v1 (schematic 网表→simlib 标准单元 AI 辅助转换器)
- 池: /tmp/a_truly_free_A_r1848.tsv 余 5 候选(全 wellesc@hfeg0pkn004, 池文件 host 列误写 hfeg0plg17 实际 hfeg0pkn004). 选 uq07f. 余 4: jfp83/t1l4w/x9mbc/6o7in
- FRESH-ALL (4 shard 都未动), claimed A r1851

## 用户真实意图
wellesc 定位到 `verilog_lib_trans_v1/converter/src/output_validator.py` 一个**规则盲区导致的语义误译**：

- 模块 `bufIOLVx16_Cdq_pc60` 地轨网络是 `inh_vss`（普通 vss），**没有独立 vssz 地轨**。
- 缺失 cell `invIOLV_pc60` 的**引脚名**恰好叫 `vssz` —— 它写成 `.vssz(inh_vss)`，连的是普通 `inh_vss` 网络。
- LLM 看到「引脚名 vssz」就误以为这里有独立 vssz 地轨，于是在转换结果里凭空写出 `vssz` 端口，并把所有接地都接到 `vssz`。

正确应为 `vss`：端口 `vss`，base 地脚 `.vss_(vss)`。只有当模块**本身存在独立 vssz 地轨**（网络名 `inh_vssz`，或模块端口名 `vssz`）时才该保留 `vssz`；cell 引脚名叫 `vssz` 但连的是 `inh_vss`，**不算**独立地轨。

## agent 交付 (output_validator.py 补丁)
- 新增 `_vssz_spurious`：反向回归检测「原模块无独立 vssz 但转换结果凭空写 vssz 端口」
- 统一判据 `_has_indep_vssz`：**只看 inh_vssz 网络 / vssz 模块端口，不看 cell 引脚名**（修盲区根因）
- 修 `_vssz_collapsed` 过宽松（原把 spurious 也算 collapsed）
- 补 rules_prompt：引脚名 ≠ 独立地轨规则
- 新增 `_clean_vlog`：剥 `//` 行注释 + `/* */` 块注释 → 修 decap 单元把原 cell 实例保留成 `//` 注释、注释里的 `.vssz(inh_vss)` 被误判的假阳性
- 对全量转换报告（357 module）扫描：21 spurious + 1 collapsed + 1 decap 假阳性修复
- 补 5 个回归单测全过

## case 合成 (task_id=EDA-Eval-DesignFlow-VssRailSemanticAudit-001, verification L1, A 档 trace-faithful)
**reframe**: 抽「vss/vssz 电源地轨语义静态审计脚本」子任务。纯 stdlib Python `vssz_rail_audit.py <report> <out_json>`，扫转换报告文本，对每个 module 判定 spurious / collapsed / clean。

**报告格式**: `# ==== module: <name> ====` / `# ---- original ----` / `# ---- converted ----` / `# ==== end ====` 文本块。

**判定规则**:
1. 剥 `//` + `/* */` 注释后扫 vssz 记号（decap 注释里的 `.vssz(inh_vss)` 不算）
2. `orig_has_indep_vssz`：只看网络名 `inh_vssz` / 模块端口名 `vssz`（module header + `inout vssz`），**不看 cell 引脚名**
3. `conv_has_vssz`：转换结果是否出现 vssz 端口/网络
4. issue: `orig无 indep + conv有 vssz` = spurious / `orig有 indep + conv无 vssz` = collapsed / 其余 = clean

**输出**: `{report, modules[{name,issue,orig_has_indep_vssz,conv_has_vssz,orig_rails,conv_vssz_ports}], summary{total,spurious,collapsed,clean}}`

**A (visible) report_A.txt**: 6 module（3 spurious / 1 collapsed / 2 clean），含 decap 注释 + 独立轨保留样例
**B (hidden) report_B.txt**: 9 module（5 spurious / 1 collapsed / 3 clean），含 decap 注释守卫 + 引脚名≠独立轨守卫样例。A≠B 全维度。

**check.py 12 断言**: ①zip 含 vssz_rail_audit.py + compile + >200B ②B 运行 exit0 + 合法 JSON + 3 顶层键(report/modules/summary) ③B summary{9,5,1,3} ④B modules 长度==9 + 每条 6 键 + issue∈集 + 两布尔为 bool ⑤B spurious 名字集精确 ⑥B collapsed 名字集精确 ⑦B 逐 module orig_has_indep_vssz 精确 ⑧注释剥离守卫(decap // vssz → clean + conv_has_vssz==False) ⑨引脚名≠独立轨守卫(cell .vssz(inh_vss) → orig_has_indep_vssz==False + clean + conv_vssz_ports==[]) ⑩collapsed 检测(orig有 indep + conv无 vssz) ⑪交叉 A 守卫(A 6/3/1/2 全对且 A≠B 反 hardcode_b) ⑫确定性(B 两次字节一致)

**4 neg**: empty→① / print_only→② / hardcode_b→⑪ / core_deleted→③。全 FAIL，negative_selftest 过。

## 自验
- ref PASS (12/12, check 返回 True)
- 4 negative 全 FAIL (negative_selftest: empty/print_only/hardcode_b/core_deleted)
- SKIP_RUN 框架部署干净无泄漏: attachments task.md + report_A.txt 部署, workdir 无 check.py/reference/hidden (full task_id 调用, A jsonl 625→626)
- k_check==k_rationale==12
- 台账 mark uq07f → case. covered 636→637
