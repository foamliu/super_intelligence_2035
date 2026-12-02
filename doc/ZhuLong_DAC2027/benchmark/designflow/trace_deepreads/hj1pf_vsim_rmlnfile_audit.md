# hj1pf — vsim `&rmlnfileb`/`gentblnfile` 建链逻辑审计

- trace: `1796190772206_hj1pf.messages.json` (eva1li @ hfeg0plg49, mc10, 143 msgs/525KB, 2026-12-02)
- domain: eda_other (verilog 仿真 Perl 驱动 vsim 静态结构审计)
- user 原话:
  - U@0: 「分析一下 `/rundata/decqa/V0/simdir/verilog/eva1li/1103_lp6tb/bin/vsim` 里 `&rmlnfileb` 被调用的所有逻辑」
  - U@40: 「把 sub gentblnfile 的建链逻辑（哪些文件从哪链接到哪、libs 是目录链接而其他是单文件链接）也一并展开讲」
  - U@46 (UVD PDF 抓取，与本题无关，舍去)

## agent 关键发现（vsim 共 2242 行）

1. **typo 检测**：全工程递归扫描，无 `rmlnfileb`（无 `&rmlnfileb;` 调用，无 `sub rmlnfileb`）。实际子程序 = `rmlnfile`（少尾 b）。
2. **`sub rmlnfile` 定义（行 1602–1609）**：`foreach $sigfile (@lnfile){ my $linkfile=$sigfile; if(-e $linkfile){ system("rm -Rf $linkfile"); } }` —— 遍历全局 `@lnfile`，对存在者 `rm -Rf`。
3. **`&rmlnfile` 调用点（仅 2 次，全在 `sub runsim` 947–1230）**：
   - 行 1194：`if($queue_name){...}` bsub/队列分支收尾
   - 行 1217：else 本地 `./verilogrun` 分支收尾
   两处清理动作相同。
4. **`@lnfile` 按 `$tbarch` 分支赋值（行 212–412）**：
   - lpddr4 (214–231)、lpddr5 (258–277: lpddr5_interface.sv/lpddr5_package.sv/lpddr5_tasks.sv/top.sv/libs...)
   - lpddr6 (311–326)，其项目文件在 `@lnprojfile` (327–340: top.sv/libs/libsdb...)
   - ddr5 (392–412)
5. **`sub gentblnfile`（1234–1277）**：`link` 模式（`copy` 在 runsim 951–954 被注释禁用）。对 `@lnfile` 每项：
   - 普通文件（1262–1274）：`$linkfiledb=$tbdir/<f>_<db_version>`；`-e $linkfiledb` 优先 `ln -sf $linkfiledb $worktb/<f>`，否则 `copy`→`cp -L` / `link`→`ln -s $linkfile $worktb/.`
   - `libs` 特例（1243–1261）：本地 `mkdir $worktb/libs` 真目录，`$linklibs=$tbdir/libs/$db_version` 优先，`ln -sf $linklibs/* $worktb/libs/.` 逐子项链接（**目录链接**，其余是单文件链接）
6. **`sub genprojlnfile`（1278–1332）**：`@lnprojfile` 孪生；先 `rm -Rf $worktb/$sigfile`（1285，比 gentblnfile 更"破坏性"）；`libs`/`libsdb` 内联链接 + analoglibs 特例 `unlink`+`cp -rL`（1292–1316，实体拷贝非软链）
7. **`$db_version` 来源**：`sub getinfortbconfig`（1574–1582）`@tbfileconfig=split(/\s+/,`grep dbversion $worktb/config/tbconfig`); $db_version=$tbfileconfig[2];`（tbconfig 的 dbversion 行第 3 列）
8. **回环关系**：runsim 开头 gentblnfile/genprojlnfile 建链 → 仿真 → 结尾 `&rmlnfile` 清 `@lnfile`（proj 类不在 `@lnfile`，不被 rmlnfile 清）。

## 合成方案

- 核心 produce = Perl vsim 驱动静态结构审计（typo 检测 + 子程序定义行号 + 调用点行号+enclosing sub + @lnfile 按 arch 分支 + gentblnfile/genprojlnfile 建链策略 + db_version 来源 + copy/link 模式状态）。纯文本可复现，独立于真实 /rundata 路径与 EDA 运行。
- 真实 `/rundata/decqa/...` 不可沙箱 → B 档 synthesized：mini `bin/vsim` + `config/tbconfig`，忠实复刻结构，arch/文件列表/行号/db_version 全不同（A 可见 vs B 隐藏）。
- CLI: `vsim_rmlnfile_audit.py <bundle_root> [--query-sub rmlnfileb]` → JSON。
- check 数据驱动独立正则复算 + 反硬编码 K 注入（注入 K 条 fresh `&rmlnfile;` 调用点，call_sites 须 == base+K）。

## cross-ref
- 与现有 NetlistExtractFlowAuditProduce-001(nknc2, vsim_aether 网表导出流程)、DcPgNetlistAuditProduce-001(i9u9z, dc.tcl write_file 分支) 主题/操作/域全不同（本题 = Perl vsim 驱动 rmlnfile/gentblnfile 建链+清理审计），非重复。
