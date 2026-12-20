# trace_deepread: 3sghm — CRC alert 假错根因 & alert-session window 修复

**trace**: zjqiao@hfeg0plg82 (10.129.8.133) session 1795490353947_3sghm (mc122, 209 msgs, 2026-11-24~27)
**domain**: spice_sim (B) · **关键词**: netlist:733 / analog:406 / hspice:89

## 用户真实意图
U0 原话：「`/home/coverage/DDR5/DRVQA/sim_setup/Compare/meas_crc_alert.sp` 这是我们目前进行 crc alert check 的脚本，你尝试着看一下该脚本，分析一下为什么会出现有时候 crc 报假错的情况（假错的原因是有两个 alert flag 时，CRC Alert Pulse Width 可以扩大两倍但是有时候识别不出来，还有就是 CRC Alert Delay Time 有时也会测量错误）」

后续 U70/U95/U106/U114/U140：给真实仿真目录让 assistant 用新脚本复检多个 corner 是否假错。U130~U160：追问 tMergeMargin 分组机理、2x 窗口判定、合并间隔 S。U190：问应用改动需哪些文件。

## assistant 工具链与关键产物
1. 读 `meas_crc_alert.sp`（.meas deck: crcerrN/AlertN/AlertpwN/AlertgapN/PERIOD）
2. 读判定脚本 `Bin/runCrcAlertChk.pl`（margin 分组 + errNum 选判据）
3. 读测试激励 `CRC001_Dualbank_act_wr_rd_err_drvqa.v`（确认 Gap0~13 双 error 场景）
4. 检索 coverage 树（无实际 .mt0），读 `Bin/meas.perl` 推断失败行格式
5. **根因**：margin = 对间距 − 0.1ns，分组规则「间距 > margin 就拆组」→ 合并对永远分不到一组（errNum=1）→ 2x 宽度被判 [12,20]tck 报假脉宽；多出 error 配 undef Alert → 负 delay
6. 写修复版 `runCrcAlertChk.pl`：**alert-session window 归属算法**（每个 flag 归到它到达时仍未撤销的脉冲；会话持续到 rise−(fall−trigger)；此前到达的 flag 合并）
7. 造 12 合成 .mt0 场景回归（3 假错场景旧 Fail 新 Pass + 6 真违例两者都抓 + 精度/合并成分宽度检查）
8. 4 个真实 silicon run 复检全 Pass：
   - CRC002 FF 1.3V 110C 6400Mbps tck=312ps：8 flag 两两合并成 4 脉冲，width 22.5/21.5/21.5/22.5 tck，delay 3.6ns
   - CRC005 SS 0.94V −40C 10400Mbps tck=192ps：15 flag = 7 合并 + 1 单脉冲，delay 8.4~8.5ns
   - CRC005 FF1.3v110C / TT0.94v25C 同结构

## reframe（便携自包含）
原任务依赖 FineSim/PDK/生产 /rundata 大目录，不可移植。reframe 为 produce 便携工具 `crc_alert_judge.py`（仅 stdlib）：读 .mt0 → 解析 crcerr/Alert/Alertpw/Alertgap/PERIOD（过滤 `= error`）→ session-window 归属 → 判定脉宽（单 [12,20]tck / 合并 [21,37]tck + 成分宽度 [12,20]tck）+ delay（[3,13]ns）→ JSON 报告。

## 关键技术点（case 合成依据）
- .mt0 格式：`  name = value`，失败行 `= error`，必须过滤不可当 0
- 归属算法：触发 flag 满足 TD_MIN≤fall−flag≤TD_MAX；会话窗 rise−(fall−trigger)；窗内后续 flag 合并
- 判据固定：TD 3~13ns / 单 PW 12~20tck / 合并 PW 21~37tck / 成分宽度 12~20tck
- A（可见）= CRC002 FF 数据（8flag/4脉冲/tck=312ps）
- B（隐藏）= 自构 11flag/6脉冲(5合并+1单)/tck=192ps — 测两分支 + anti-hardcode
