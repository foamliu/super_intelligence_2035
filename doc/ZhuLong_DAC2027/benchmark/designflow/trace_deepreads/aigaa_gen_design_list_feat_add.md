# 深读 aigaa — gen_design_list.pl 三特性增强

- session: 1795496333773_aigaa.messages.json
- user/host: e0043890 @ hfeg0plg76 (mc=49, rtl:355/verilog:48)
- agent: lead, 113 msgs (user+assistant), 2026-11-24
- domain: digital (CXDP 前端流程 utility Perl 脚本增强)

## 真实任务
用户在 CXDP SoC 前端流程里维护 `gen_design_list.pl`（读 design_cfg + proj_cfg，解析 designlist，展开 glob，写 designlist.f）。三轮迭代各加一个特性：

1. **U#0** (msg #0)：`$PROJ_CFG` 里 `CXDP_PROJ_SHARED_RTL_FILES` 若非空，把该变量定义的文件 list 加到输出的 filelist 中（glob 展开 + 去重）。
2. **U#35** (msg #35)：bug — `*.v` glob 进了，但 `hand_code_cells.v`（在 `\` 续行行上）没进。根因：`parse_cfg` 只认单行 `KEY=VALUE`，续行被丢。修 `parse_cfg` 支持 `\` 行续。
3. **U#75** (msg #75)：再加一个功能——filelist 里路径开头是 `~` 则解析为主目录。

## agent 路径
- 因 editor 工具 writableRoot 限制，agent 用 python-runner/shell-runner 跑 patch 脚本改远端 .pl（cp 备份 → 字符串替换 → perl -c 验）。多次 patch 失败重试（escaping、insert_line 误用、resolve_tilde sub 漏写），最终全绿。
- 最终 gen_design_list.pl：parse_cfg 支持 `\` 续行；expand_list 与 shared-RTL handler 调 `resolve_tilde`；resolve_tilde 用 `$ENV{HOME}`（fallback getpwuid）做 `s{^~($|/.*)}{$home$1}`。

## 子任务物化（B 档 synthesized）
取「给一份精简但保真的 gen_design_list_original.pl（含 parse_cfg 单行 / expand_list glob / MAIN），要求交付加好 3 特性的 gen_design_list.pl」造题。
- A 可见：original.pl + design.cfg + proj.cfg（多行 `\` 续行 CXDP_PROJ_SHARED_RTL_FILES，含 `~` 路径）+ designlist（含 glob 与 `~`）+ rtl/ 真文件。
- 隐藏 B：不同 cfg（不同 shared RTL、不同续行结构、不同 `~` 路径）、不同 designlist、不同 rtl 文件。
- check：`perl` 跑候选脚本于 B，校验 designlist.f：designlist glob 展开、shared RTL（含续行行 + tilde）追加、tilde→$HOME、去重、排序、绝对路径。A 跨输入守卫 + 3 次确定性。
- 独立 oracle：check.py 不导入 reference solution，手写 EXPECTED_B 比对。

## 断言（≥8）
1. zip 含 gen_design_list.pl
2. perl -c 退出 0
3. B 运行产 designlist.f 且行数正确
4. B 含 designlist glob 展开的文件
5. B 含 designlist 里 `~` 路径解析到 $HOME 的文件
6. B 含 shared RTL 第 1 行 glob 展开的文件
7. B 含 shared RTL 续行行的 `~` 路径解析文件（续行被 parse_cfg 合并）
8. B 去重（无重复行）
9. B 排序（升序）
10. B 全行绝对路径（以 / 开头）
11. B 不含未声明文件（如别的目录的 .v）
12. 跨输入 A 守卫（A 运行 exit 0 且产期望文件集）
13. 3 次确定性（字节一致）
14. 空 shared RTL 变种：shared 变量为空时输出只含 designlist 文件（特性 2 条件化）

## negatives
- naive_stub.pl：空脚本（仅 #!/usr/bin/env perl）。
- print_only.pl：硬编码 print A 的期望列表（不读 cfg）。
- delete_core.pl：parse_cfg 不处理续行 + 不加 shared RTL（只过 perl -c）。
全 FAIL。

## 关系声明
- 同 trace (aigaa) 此前无 case（首次）。
- 同 user/project 不同 trace 已有 DesignListGen-001 (uiqz1, CXDP 建目录/RTL list 生成)，不同子任务，CROSS_TRACE 非 dup。
