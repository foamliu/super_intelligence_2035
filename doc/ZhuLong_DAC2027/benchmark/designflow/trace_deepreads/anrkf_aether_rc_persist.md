# anrkf deepread — Aether aether.rc 重启不生效诊断

**trace**: shwanlai / hfeg0pgn005 / 1795485556130_anrkf.messages.json / mc103 / 56 msgs / 414KB
**domain**: layout_aether (Aether 工具 env-config / debug-Q&A)
**session**: aether:1761 heavy

## 用户意图（USER#0 逐字）
> 我每次vir重新启动DM后，设置都会保存到~/.empyrean/aether.rc但是每次重启后设置都没有生效，帮我看下什么原因

USER#26 追加报错：`cp $EMPYREAN_HOME/tools/aether/data/aether.ini ~/.empyrean/aether.ini` 报 `No such file or directory`（因为 $EMPYREAN_HOME/tools/aether/data/ 不存在，真实路径走 aether_new 符号链接）。

## 真实环境事实（从 tool_result 抽取）
- `~/.empyrean/` entries: `aether.rc`(file, mode 0664, owner shwanlai, 15341 bytes / 602 行) + `Argus/` `cell_map/` `logs/` `plm/` 4 目录。**无 aether.ini**
- env: `EMPYREAN_HOME=/apps/empyrean`；`PANDA_HOME` 未设；`HOME=/home/shwanlai`
- `which aether` → `/apps/empyrean/tools/aether_new/bin/aether`
- 符号链接: `/apps/empyrean/tools/aether_new` → `/apps/empyrean/aether/Aether_2025.09.sp1.hf7_linux-x86_64_rh6_20260826`
- 默认 aether.ini 模板: `/apps/empyrean/tools/aether_new/tools/aether/data/aether.ini`（注意 aether_new/tools/aether/data/，不是 $EMPYREAN_HOME/tools/aether/data/）
- aether.ini 搜索顺序（模板注释）：① Aether run directory ② $HOME/.empyrean/aether.ini ③ $PANDA_HOME/data/aether.ini
- 模板内含 `Aether=$HOME/.empyrean/aether.rc`（带 $HOME 变量，通用写法）
- 另有 `/apps/empyrean/aether/tools/aether.ini` 用相对 `Aether=./.empyrean/aether.rc`（仅适用从特定目录启动）
- 运行目录 `/home/shwanlai`（及项目子目录）无 aether.ini

## 根因
Aether 启动按 3 层搜索 aether.ini，逐层失败：
1. run directory 无 aether.ini → 跳过
2. `~/.empyrean/aether.ini` **不存在** → 跳过 ❌
3. `$PANDA_HOME/data/aether.ini`：PANDA_HOME 未设 → 跳过

→ Aether 完全没加载任何 aether.ini → 无 `Aether=~/.empyrean/aether.rc` 入口 → DM 设置虽保存到 aether.rc 但重启后被忽略。

## 修复
1. `cp /apps/empyrean/tools/aether_new/tools/aether/data/aether.ini ~/.empyrean/aether.ini`
2. 确认含 `Aether=$HOME/.empyrean/aether.rc`（模板自带，验证）
3. 重启 Aether，console 应打印 aether.ini 加载信息

## 抽离的离线可判分子任务
agent 实现 `diagnose_aether_rc_persist(snapshot_path) -> dict`：读环境快照 JSON（home_dir / env / empyrean_dir_entries / run_dir_entries / aether_symlink / aether_ini_template_path / aether_ini_files{path:content} / aether_rc_info / symptom）→ 模拟 3 层 aether.ini 搜索链 → 解析每层 Aether= 行（处理 $HOME 变量 / 注释 / 相对路径）→ 判 aether.rc 是否被加载 → 定位 root_cause（missing_aether_ini / aether_line_missing / wrong_aether_line / run_dir_shadow / missing_aether_rc / ok）→ 给 install_real_path(符号链接解析) + template_path + fix_steps。

- A = 真实 shwanlai 环境（missing_aether_ini）
- B = hidden 合成 linyu 环境（aether.ini 存在但 Aether= 行被注释 → aether_line_missing）
- B2 = hidden 合成 caiyf 环境（run_dir aether.ini 用相对 Aether=./.empyrean/aether.rc 影响正确的 home aether.ini → run_dir_shadow）
- A≠B≠B2（用户/安装版本/路径/root_cause 全不同）反硬编
