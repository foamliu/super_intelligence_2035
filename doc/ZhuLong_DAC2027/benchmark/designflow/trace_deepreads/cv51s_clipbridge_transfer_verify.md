# cv51s — Win→Linux 剪贴板桥 接收监控 + 文件传输完整性核验

**trace**: `1795829417524_cv51s.messages.json` (chentong@hfeg0pkn003, 276 msgs / 144 user / 132 assistant, 928KB, agent=lead)
**scan**: post-scan session (ts 1795829417524 晚于 041358 scan), 不在 summary.tsv, r1857 发现的 5 条 fresh 之一, r1860 留待后续, 本轮 r1861 收口.
**match**: mc113 (verilog:206 / lvs:61 / netlist:54)

## 用户真实意图链（按时间顺序）

- U2 `我们这边的检测频率是多高就是每多长时间检测一次 win的东西 发送中文 linux 端可以收到吗 如果有中文 那么存在文档中的时候要用 utf8`
- U3 `将接受路径中的东西删干净 我要重新发了`
- U41 `如何最终验证 两端的文件确认互传成功了 并且文件一致 内部没有乱` ← **核心：文件完整性核验**
- U43 `好的先把脚本启动 等我发ok 你就直接接受`
- U49 `停脚本` / U51 `重新准备 我说ok你就接收` / U54 `关闭脚本`
- U57 `是否可以模拟当前剪贴坂上有东西 或者这样 home中有一个daifasong 你直接将daifasong中的三个文件 发送到daijieshou` ← **核心：本地传输验证**
- U87 `在每次发送并收到之后 会发一个回执吗` ← **核心：ACK 回执**
- U95 `1. 单实例锁 2.ui界面 3.启动之后关闭terminal`
- U123 `不要弄桌面版 我只是问一下`
- U126 `但是我已经关闭了 为何还在` ← 幽灵进程
- U138 `之前的那种 关闭了程序还会存在幽灵程序的问题修复了吗` ← 优雅退出
- U144 `我能将脚本单独放在桌面吗 如果可以 你帮我放`

## 真实脚本与协议

目录 `/home/chentong/auto_fuzhizhantie/`：
- `clipbridge_linux.py` (600 行, 26KB) — Linux 端接收 App（tkinter UI + 后台接收线程 + 单实例 flock + 优雅退出）
- `clipbridge_proto.py` (5267B) — **协议核心（纯标准库，两端共用）**：帧编解码 + sha256 对账 + 原子写 + 文件名白名单 + 断点续传状态
- `_bg_receiver.py` / `_bg_sender.py` — 后台接收/发送进程
- `_local_transfer_test.py` (96 行) — 本地端到端验证：daifasong 3 个 .spf → daijieshou，启动收发进程，核对哈希与落盘
- `daifasong/` 3 个 .spf (AIOI21D1/D2/D4FSP51H204L6W35T6SVT.spf, 37K/55K/94K)
- `daijieshou/` 接收目录

### CLIPBRIDGE 帧协议（来自 clipbridge_proto.py）
- `CLIPBRIDGE|v1|DATA|<filename>|<seq>|<total>|<sha8>|<base64payload>` (8 段)
- `CLIPBRIDGE|v1|META|<filename>|<total>|<file_sha256>` (6 段)
- `CLIPBRIDGE|v1|ACK|<filename>|<seq>|<status>|<extra>` (7 段)
- `CLIPBRIDGE|v1|DONE|<filename>|<status>|<extra>` (6 段)
- sha8 = sha256(b64_string)[:8]；每帧校验 sha8，每文件校验 sha256
- 文件名白名单 `^[A-Za-z0-9_.\-]+$`（拒绝 `..`/`/`/`\`/绝对路径/非 ASCII）—— 注意：中文是**内容**用 UTF-8，不是文件名
- atomic_write：`.tmp` + `os.replace`
- split_file：按行分块（chunk_lines）

### _local_transfer_test.py 关键流程
1. 列 src 文件 + 打印 sha256 前 12 位
2. 清 dst + 清剪贴板 + 清标记文件
3. 启动 `_bg_receiver.py`（后台），等 `.cb_recv_started`
4. 启动 `_bg_sender.py <files>`，等 `.cb_send_done`（90s 超时）
5. 等 dst 落盘（20s）
6. 逐文件 `sha256(src)==sha256(dst)` → `SHACONFIRM` / `MISMATCH`
7. 打印 `===== 结果: N/N 文件哈希一致 =====`，exit 0 if all match else 2

## agent 流水线
read clipbridge_linux.py → editor 改 UTF-8/单实例锁/优雅退出/ACK 回执 → 写 _local_transfer_test.py + _bg_sender.py → 跑本地传输测试 → 修 ghost process（_stop_flag + 标记文件清理）→ 单实例 flock（第二次加锁被拒）→ nohup 后台 UI → 拷脚本到桌面.

## produce-task 化（B 档 synthesized）
trace 真实传输经 X 剪贴板（DISPLAY=10.129.8.122:1002.0 + Xauthority + tkinter），不可在通用沙箱复现。**可测核心 = 协议 + 完整性核验**：抽成 headless in-process 传输+核验脚本 `local_transfer.py`（纯标准库，自包含），捕获用户三连意图（U41 文件一致 / U57 N 文件传输 / U87 回执）。

A 档为何不可行：X 剪贴板传输依赖特定 DISPLAY + Xauthority + tkinter + 600 行 App，沙箱不可复现；可验交付是协议+核验核心。B 档 synthesized：用真实协议格式（clipbridge_proto.py 的 CLIPBRIDGE 帧）+ 真实用户意图，合成 headless in-process 版本。

判分巧思：把用户三连意图做成硬断言——SHACONFIRM per file（U41）、N/N 文件哈希一致（U57）、ACK/DONE 帧回执（U87）+ 原子写无 .tmp 残留 + 空/中文内容/分块 + 确定性重跑。

## sibling
- Dbc2FsAnchorPort-001 (8zbfs, family_base 锚点 DBC→FSP)
- ZaocuoWin2LinuxPortProduce-001 (tofo3, Win→Linux 移植)
- FaultInjectExamProduce-001 (v9tjy, 考卷工厂 N 错)
- VlogMode1SwapProduce-001 (hw1f3, vlog_swap 模式一互换)

本 case 区别：聚焦**文件传输完整性核验**（协议帧 + sha256 对账 + ACK 回执），不判锚点/互换/考卷生成。
