# Deepread — xodzc (rongjiez@hfeg0plg58, mc13, waveform, 58 msgs)

## 真实任务（用户意图）
用户问 `compare_wave_new.pl` 脚本的一个边界行为：当 a2d 导出的 vec 文件**只有表头没有数据行**（
```
#format table ## [WaveView] saved 15:11:22 Mon Nov 23 2026
#logic 1
TIME v(dq0<1>)
```
其他什么都没有），但对应的 Exp 文件**有数据**时，脚本会怎么处理。

这是**代码行为分析 Q&A**：trace compare_wave_new.pl 在「a2d 空 / Exp 有数据」场景下走哪条代码路径、输出什么、是否报错/标 mismatch。

## 会话过程（agent=pi/lead, INCOMPLETE 分析型）
- msg0 用户提问 + 附 compare_wave_new.pl 全文（perl, 1700+ 行）
- agent 分段 read_files compare_wave_new.pl: 360-780 / 780-1200 / 1200-1450 / 1450-1700 / 200-360
- search_codebase 找 `sub readVec`/`sub build_grid`/`sub filterSkipSigs`/`sub getConfig`/`ztypeEXPSigList`（多数 No results，因为 search 跨 58 文件非单文件）
- 关键函数定位：
  - `vec_file($sig)` → `$debug_dir/<sig>.vec`（a2d fsdb 导出，去 `<>` 角括号）
  - `chkTypeJumpFromFSDB($sig)` → 读 vec_file，按 `^\s*([-+]?\d\S+)\s+([01ZXxz])` 匹配数据行
  - `build_grid` / `shift_signal` / `filterSkipSigs` / 比较主循环（exp wave 有数据 vs a2d 空）
  - exp 信号映射：a2d 名 `dq0<1>` → exp 名 `exp_DQ0<1>`（大小写+前缀）
  - 配置项：`shift_tolerance` / `shift_step` / `sampling_pre`（1450-1700 区段解析）
- 分析要点：a2d 空 ⇒ 数据行正则匹配 0 条 ⇒ vec_file 返回空列表 ⇒ build_grid 对 a2d 侧得空网格 ⇒ 与 exp 侧非空网格比较 ⇒ 路径取决于「空 a2d 是否被 filterSkipSigs 跳过 / 是否在主循环触发 mismatch / 是否输出 [INFO] empty a2d」

## reframe 候选（LIVE-NA [L0,L1], waveform 域）
spec-JSON 驱动纯 Python `vec_empty_handler_report.py(spec.json → report.json)`，剥离真实 .pl/.vec I/O。
- spec 描述：vec 数据行正则、信号映射(a2d→exp 名转换规则)、a2d 侧 vec 内容(空/有数据)、exp 侧 vec 内容、filterSkipSigs 跳过规则、比较逻辑(grid 对齐+shift+mismatch 判定)、配置(shift_tol/step/sampling)
- 核心算法：R1 vec 解析(按正则抽 (time,value) 数据点) R2 信号名映射(a2d↔exp) R3 a2d 空检测(0 数据点→is_empty) R4 filterSkipSigs 判定(空 a2d 是否被跳过) R5 grid 构建(空侧→空网格, 有数据侧→时间对齐网格) R6 shift 对齐(按 shift_step 在容差内滑动) R7 mismatch 判定(空 vs 非空⇒分类: SKIPPED/ALL-Z/EMPTY-A2D-MISMATCH) R8 输出分类(INFO/WARN/ERR + result_code) R9 determinism_md5
- 同族 r1705-r1722 spec-gen 族不同对象(vec 空数据处理行为 vs vcap 标注/VohVol 测量/眼图切片)
- A/B token 完全不相交(不同信号名/不同正则细节/不同 exp 内容/不同 shift 参数)

## 状态
- 本轮 r1723 claim + deepread，**DEBT: 1 未合成**（本轮预算耗尽于候选筛选：neh60 已是 Dvohdv2ZqRefFix-001 故弃, 转采 mc<10 长尾 xodzc fresh）
- 下一轮 r1724 合成单轮闭环
