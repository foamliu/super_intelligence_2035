# Deepread: sytbv — vsim_aether netlist/netlist_pt 顺序竞争修复 (jackliu)

- **trace**: `1795656414254_sytbv.messages.json` @ `hfeg0plg95:/home/jackliu/.cline/data/sessions/` (606KB / 83 msgs)
- **user**: jackliu, host hfeg0plg95
- **scan**: ssh_eda_search_20261129_105751, mc=131, kw: netlist:3581;verilog:1867;aether:397;schematic:72;analog:44;lib.defs:43;primetime:28;virtuoso:20
- **domain**: verification (LPDDR5 verilog sim flow + PrimeTime SDF 生成 + Perl 脚本修复) — A shard
- **claimed**: r1700 (trace_ledger_A, status=claimed)
- **scansync note**: r1687 fullscan 把 sytbv 算作 shard_A_new_mc10 的 3 条 "cross-domain DRIFT" 之一（误判：aether:397/schematic:72 被当 C-drift），实际 primetime+netlist+verilog 主导 + 真实交付件是 Perl 脚本修复，是**地道 A 域 verification**。本深读纠正 scansync 的域误判。

## 真实意图（单交付件长会话）

用户在 `/proj/ddgoa/V0/simdir/verilog/jackliu/verilog.lpddr5.ddgoa.netlistTT/` 跑 LPDDR5 verilog 仿真 flow：
```
/proj/ddgoa/V0/sim/verilog/lpddr5_tb/bin/vsim_aether -n -m --sdf tt -q pt &
```
报错 `Netlist progress is abnormal! Please kill progress and retry!`，pt.log 显示 `Error: Cannot find design 'WOWTOP'. (DES-004)`。

### 诊断链条（agent 用文件证据逐层定位）
1. pt.log 真正根因：`Premature end-of-file reading '.../pt_dir/netlist_pt'. (SVR-6)` → `read_verilog "netlist_pt"` 读到一半 EOF → `link_design WOWTOP` 失败 DES-004 → 后续全 DES-001。
2. 文件完整性核查（agent 写 check_netlist2.py）：
   - `netlist`（52.7MB）✅ 完整 `endmodule // WOWTOP`
   - `pt_dir/netlist_pt`（14MB）❌ 在 `I_SpinvGFx4_140_0_` 中间截断，无 endmodule
   - 磁盘 33TB 空闲（排除盘满），无 lock 文件
   - emy.log: `Finished: emy2verilog / 100% / 0 errors` → 主网表导出成功
3. **用户纠偏（U2，判分「牙」锚点）**：用户指出根本原因是 **netlist 出现得比 netlist_pt 晚** → 竞争；参考目录 `V0_WOWTOP_2026Nov16.190904` netlist 比 netlist_pt 早 2 分钟 → SDF 正常。
4. agent 用 mtime 铁证验证（check_order.py）：
   - 参考目录: netlist 20:38:28 / netlist_pt 20:40:15（早 2min）✅ SDF 生成
   - 失败目录: netlist 22:21:33 / netlist_pt 22:02:12（netlist_pt 早 19min）❌ 截断

### 脚本根因（agent 读 bin/vsim_aether 第 496-567 行 + 1673 + 1730）
`vsim_aether` 的 `-n --sdf` 流程用 `Parallel::ForkManager` 并行跑两分支：
- `ptnrun`（pt_dir）: `emy2netlist ... -o netlist > emy.log &` → `netlistwaitprogress(ptrundir,"emy.log","PTNetlist")` → `genptverilognetlist`（读 pt_dir/netlist 写 pt_dir/netlist_pt）→ `pt_shell -f sdf.tcl`
- `normalnrun`（netlist/）: 普通仿真网表

**bug 在 `netlistwaitprogress`（line 1815）**：判断条件是 `grep -E '0 errors' $logfile` → emy.log 早期就可能出现 "0 errors"（甚至残留 log），但 `netlist` 文件还没 flush 完。于是提前返回 → `genptverilognetlist` 读半成品 netlist → 产出截断的 netlist_pt → PT 读 EOF → DES-004。

### 用户的修复尝试（U6，判分「牙」锚点 #1）
用户改了 `/proj/ddgoa/V0/simdir/verilog/jackliu/run_script_2/vsim_aether_1126`，在 ptnrun 分支 line 581 加了：
```perl
&netlistwaitprogress($ptrundir,"emy.log","PTNetlist");
print "Start to generate SDF, Please wait!\n";
&wait_netlist_complete("netlist");#jack          # <-- 用户加的调用
if(-s "netlist") { &genptverilognetlist; ... }
```
**但用户忘了定义 `wait_netlist_complete` 子函数** → Perl 运行时 `Undefined subroutine &main::wait_netlist_complete called at line 581` → netlist_pt 永不生成 → 比原竞争更糟（每次必失败）。

### 最终交付件（agent msg 70-82）
agent 用 make_full_fixed.py 读取用户的 vsim_aether_1126，把 `wait_netlist_complete` 子函数精确插入到 `sub netlistwaitprogress {` 之前（line 1784），写出完整新版 `/home/jackliu/Desktop/vsim_aether_1126_fixed`（1997 行，69045 字节）。校验：
- ✅ `perl -c` syntax OK
- ✅ 除插入的 31 行子函数外，其余与原文件逐字节一致
- ✅ 调用行 `&wait_netlist_complete("netlist");#jack`（581）保留，现在能解析到定义
- ✅ given/when experimental 警告是原文件本有，与本次无关

**wait_netlist_complete 子函数逻辑（line 1784-1814，agent 设计）**：
```perl
sub wait_netlist_complete {
    my($file) = @_;
    my($lastsz, $stable, $poll) = (-1, 0, 0);
    while($poll < 90) {              # 最多 90*10s = 15min
        sleep 10; $poll++;
        my $sz = (-s $file) // 0;
        my $has_end = 0;
        if($sz > 0) {
            open(my $fh, "<", $file) or next;
            $fh->seek(0, 2); my $pos = $fh->tell();
            $fh->seek(($pos > 120) ? ($pos-120) : 0, 0);
            my $tail = ""; read($fh, $tail, 120); close($fh);
            $has_end = 1 if($tail =~ /endmodule/i);
        }
        if($sz == $lastsz && $has_end) { $stable++; } else { $stable = 0; }
        $lastsz = $sz;
        if($stable >= 3) { print "netlist [$file] fully written (size=$sz). Proceed to netlist_pt.\n"; return 1; }
    }
    print "Warning: netlist [$file] not confirmed complete; force proceed.\n"; return 0;
}
```
即：轮询文件大小连续 3 次稳定 + 末尾 120 字节含 `endmodule` → 认定写完整放行；超时 force proceed。

## 造题方案（下轮 r1701 交付）

**L1，judge_layers=[L0,L1]，self-contained 可 subprocess 验（perl -c + grep + 提取子函数实跑 on 测试 netlist 文件）**。

### 附件 A（broken，SUT 可见）
真实 `vsim_aether_1126` 的 **broken 形态**：从抓到的 v1126_fixed.pl **删掉 `sub wait_netlist_complete { ... }` 整块（line 1784-1814，31 行）**，保留：
- line 581 调用 `&wait_netlist_complete("netlist");#jack`（用户的调用，sub 未定义）
- `sub netlistwaitprogress`（buggy grep "0 errors"，原样保留）
- `sub genptverilognetlist`（原样保留）
- ptnrun 分支 Parallel::ForkManager 结构
- 全部其他 23 个 sub 原样
→ SUT 收到的是「有调用、无定义」的 broken 脚本（perl -c 通过，运行时炸）。

**注意体积**：v1126_fixed.pl = 69045 字节 / 1997 行。broken 形态 ~66000 字节。作为单文件附件可接受（r1699 CxDPStaCreator 14 附件也类似量级）。**无需脱敏**（任务书 §1：全产物保留，只 mask key/token/密码；本脚本无敏感凭据）。

### 隐藏 B（broken 变体，check 只跑 B）
构造一个**结构同构但具体值不同**的 broken 变体，防背题：
- 顶层模块名 `WOWTOP` → `DDGOATOP`（全局替换）
- corner `tt` → `ss`（在 --sdf 相关注释/默认值）
- netlist 文件夹时间戳 `2026Nov25.201840` → `2026Nov28.031205`
- `&wait_netlist_complete("netlist");#jack` → `&wait_netlist_complete("netlist");#leon`（注释 tag 不同）
- 调用行位置略移（在 netlistwaitprogress 后第 2 行 vs A 第 1 行）
- `sub wait_netlist_complete` **仍然缺失**（broken 形态）
→ B 与 A 在模块名/corner/时间戳/注释 tag/调用行偏移 上均不同，但修复任务同构。

### 任务说明（prompt，A 档 trace-faithful）
用 trace 用户原话（U0+U2+U6）写真实场景：用户跑 vsim_aether -n -m --sdf tt -q pt 报 DES-004，根因是 netlist_pt 抢在 netlist 完整前生成（netlistwaitprogress 只 grep "0 errors" 不查文件完整性）；用户已在 vsim_aether_1126 的 ptnrun 分支加了 `&wait_netlist_complete("netlist")` 调用但忘了定义子函数。**交付**：修复后的完整 vsim_aether_1126（zip），要求 (a) 定义 wait_netlist_complete 子函数，真正轮询 netlist 文件大小稳定 + 末尾 endmodule 才放行 genptverilognetlist；(b) 其余一字不动；(c) perl -c 通过。

### reference 解
= 抓到的 v1126_fixed.pl 本身（即 agent 在 trace 里交付的版本）。对 B 变体，reference 解 = 把同一 wait_netlist_complete 子函数插入 B 的 `sub netlistwaitprogress` 之前（逻辑同，只是 B 的模块名等不同）。

### check.py（≥11 条独立断言，subprocess 真跑 on B）
1. zip 合法 + 解出唯一 .pl 脚本
2. `perl -c delivered.pl` exit 0 + 含 "syntax OK"
3. delivered 仍含调用 `&wait_netlist_complete(` 在 ptnrun 分支（未被删）
4. delivered 含 `sub wait_netlist_complete` 顶层定义（grep `^sub wait_netlist_complete`)
5. 子函数体含 `sleep`（真轮询，非空循环）
6. 子函数体含 `-s $file` 或 `-s` 文件大小检查
7. 子函数体含 `endmodule` 末尾匹配（tail seek + regex）
8. 子函数体含 `seek`（读末尾）
9. **diff 验证**：delivered 去掉 wait_netlist_complete 子块后，与 broken-B 逐字节一致（只插了这一段，其余不动）—— 用 perl/python 抠掉 `sub wait_netlist_complete { ... }` 块后 bytes compare
10. **真跑子函数 on 测试 netlist**：从 delivered 抽出 wait_netlist_complete 子函数，拼一个 driver 脚本调它：
    - 完整 netlist（含 endmodule，大小稳定）→ 返回 1（放行）
    - 截断 netlist（无 endmodule）→ 不返回 1（不误放行；返回 0 或超时）
    （用 perl -e 拼子函数 + driver，subprocess 跑，断言 exit/输出）
11. `netlistwaitprogress` 子函数原样保留（grep `sub netlistwaitprogress` + 仍含 `0 errors` grep 模式 —— 确认没误改原 bug 修复点之外的东西）
12. 确定性：3 个随机种子（对 delivered 抽 sub 跑 driver，netlist 文件字节顺序随机排）结论一致

### negatives（≥3，全 FAIL）
- **neg_stub**: 交付空 .pl / 只 `print "syntax OK"` → perl -c 通过但断言 3/4/9 FAIL
- **neg_noop**: 原样返回 broken-B（sub 仍缺失）→ 断言 4（sub 定义）FAIL + 断言 9（diff 后等于自身但 sub 缺）FAIL + 断言 10（抽不出 sub 跑）FAIL
- **neg_stubsub**: 定义一个 `sub wait_netlist_complete { return 1; }`（不轮询不检查 endmodule）→ 断言 5/6/7/8（子函数体特征）FAIL + 断言 10（真跑：截断 netlist 也返回 1 → 误放行）FAIL

## 判分「牙」锚点总结（trace 用户纠错）
1. **sub 必须定义**（用户原版忘了 → 运行时炸）→ neg_noop 必 FAIL
2. **sub 必须真轮询大小+endmodule**（不能 return 1 了事）→ neg_stubsub 必 FAIL
3. **只插这一段，其余不动**（agent 在 trace 里逐字节校验过）→ diff 断言
4. **调用行保留**（用户的 `#jack` 调用不能删）→ 断言 3
5. **netlistwaitprogress 不动**（不修原 bug，只加守卫）→ 断言 11

## DEBT
**DEBT: 1 deepread(sytbv)未合成** → r1701 交付 case `EDA-Eval-DesignFlow-VsimNetlistOrderFix-001`（verification L1, judge_layers=[L0,L1], 12 断言, 3 neg）。附件 A/B = 真实 vsim_aether_1126 broken 形态（已抓 v1126_fixed.pl 在 .scratch/r1700/，broken = 删 sub 块；B = 模块名/corner/时间戳/tag 变体）。reference = v1126_fixed.pl 同款 sub 插入。
