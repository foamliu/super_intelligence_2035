# Deepread — trace 1795414228358_tzp0r (shanliny@hfeg0plg107, mc270, characterization)

## 真实任务

shanliny 在 `hfeg0plg107` 上维护 MOS compara 角点采样/归档工具 `mos_compara.py`
（characterization 流，ver2 目录，2698 行）。工具读一份 INI 风格 corner-sample 配置
（`mos_compara_corner_sample.txt`，`[GROUP]` 段，key 空格分隔多值），按笛卡尔积展开
成 corner spec，每个 spec 算一个**归档 tag** 据此建独立目录归档仿真产物，再用 SP 模板
（`mos_compara_default_template.sp`）渲染每个 corner 的 `.sp`。

真实配置（trace msg#11/17）：
```
[TEST]
dspf = CXN4HC1PS64X8M4B2C1R1W1BW1RE1_FS.dspf.TYPICAL_25
lib_path = /proj/lacaa/V0/model/current_PF_v0d1_Rev03/hspice/model.lib
lib_section = ssg_mos_varactor_fs
tran_stop = 3n
temp = -40 25 125
```
期望 1×3=3 corner，用户报告跑出 9+。

## 用户报告的 bug 链（9 个子问题，全部真实）

1. **U#1 corner 数对不上**（9 vs 3）：排查结论是当前代码+配置实际只产 3 spec，9 个是
   `.pyc` 旧缓存 / 旧配置残留。分析题，非代码 bug。
2. **U#25 加 log**：`setup_logging` + `_LogTee` 把 stdout/stderr 同时 tee 到终端 + log 文件，
   `parse_args` 后立即启用，行缓冲实时刷盘。
3. **U#49 归档目录挤一起**：`ddir = base_out_dir / spec.group_name / dspf_p.stem` 只按
   group+dspf 分级，**没把 temp/lib_section 编进去** → 3 个 temp 的 corner 全挤同目录。
   修复：改用 `spec.tag`（已含 group+dspf+temp+lib_section）。
4. **U#69 新变量没增量归档**：tag 不含 `tran_stop` 和 `lib_path` → 加 `tran_stop=3n 5n`
   时 tag 不变 → 冲突。修复：把 tran_stop、lib_path（crc32 短哈希）编进 tag，tag 值
   安全化（`[A-Za-z0-9._+-]`）。
5. **U#122 同 dspf 重复解析 6 次 + `max() arg empty`**：Phase 1-2（解析 1M 行 DSPF）
   每 temp 重复；analyze_only 回调又跑满 Phase 1-6。修复：`_DSPF_PARSE_CACHE` 进程级
   缓存；analyze_only 时 `_skip_sim_gen=True` 跳过 Phase 3-6 生成。
6. **U#151 `<<dspf>>` 没替换**：模板 `.inc '<<dspf>>'`，`write_sp_file` 只传
   `<<netlist_relpath>>` → 仿真报 `unable to read file '<<dspf>>'`。修复：variables 加
   `"dspf": netlist_relpath`。
7. **U#225 缩进 bug**：`post_net`/`split_net` 缩进少了 4 空格跑到 else 外，`netlist_dir`
   未定义。修复：修正缩进。
8. **U#259/U#281 `_analyze_only` 旧名残留**：rename 成 `_analyze_only_var` 后 3 处漏改。
9. **U#301 xlsx Sheet2 贡献百分比全 null**：analyze_only 时 `job_tags` 跳过 sweep 标签 →
   `sweep_metrics` 全空 → contrib 全 null。修复：analyze_only 也加 sweep 标签。

## 合成决策

trace 是 371-msg 多 bug 调试会话，子问题横跨 PDK/庞大产物（DSPF 1M 行、仿真结果、xlsx）
与可便携纯 Python 逻辑。**抽取最可便携、可自验证的子任务**：corner 展开 + 唯一 tag 生成 +
SP 模板占位符替换（对应 bug #3/#4/#6/#tag 安全化）。

- 公开 A：buggy `corner_expand.py` + `config_A.ini`（真实样本脱敏）+ `template_A.sp`。
- 隐藏 B：2 dspf × 2 lib_section × 2 tran_stop × 2 temp × 2 vdd = 32 corner，含自定义变量 vdd。
- check 12 条独立断言：corner 数=笛卡尔积全展开、所有 tag 唯一、每个 tag 编码每个维度
  （temp/lib_section/tran_stop/lib_path 哈希/vdd）、tag 安全化、渲染文件数=32、无残留
  `<<...>>`、渲染文件含已替换 dspf。
- 负样本：buggy 原版（tag 4/32 唯一→FAIL）、always_pass（tag 全 "X"→FAIL）、print_only
  （无文件→FAIL）。reference solve.py PASS。

DSPF 解析缓存 / analyze_only / xlsx 贡献等需 PDK 或庞大产物的子问题不入本 case（留待后续）。

## 真实性

- trace_source: shanliny / hfeg0plg107 / 1795414228358_tzp0r / mc270
- 配置结构、tag 格式、`<<dspf>>` 模板、bug 现象均逐字来自 trace（msg#11/17/151 等）。
- 路径脱敏（`/proj/lacaa/...` → `/proj/models/...`），结构不变。
