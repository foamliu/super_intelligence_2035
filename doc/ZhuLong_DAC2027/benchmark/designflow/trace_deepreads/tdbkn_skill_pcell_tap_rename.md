# Deepread: 1795244789633_tdbkn (hktklin @ hfeg0pkn002)

- shard: C, domain: layout_virtuoso, mc=205
- case_id: EDA-Eval-DesignFlow-SkillPcellTapRename-001
- trace file: `/home/hktklin/.cline/data/sessions/1795244789633_tdbkn/1795244789633_tdbkn.messages.json` (310 KB, 77 msgs: 40 user / 37 assistant)

## 真实用户意图

hktklin 维护 Virtuoso SKILL pcell 库，目录
`/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/skl/L20/AMN3P/` 下有一批 `*_SKILL.il`
文件，库名 `tap_p`，cell 名带 `_SKILL` 后缀。用户多次重复同一请求（U0/U18/U22/U29/U35）：

> 如下路径 …/AMN3P/ 文件中内容为 tap_p 的改为 lacaa_common，内容 _SKILL 删除

即：
1. 文件内容里 `tap_p` → `lacaa_common`（库名 `ddGetObj("tap_p")` 为主，但实际是盲替换）
2. 文件内容里 `_SKILL` 删除（cell 名后缀、注释里的）
3. 文件名不改

U18 变体：「再检查下这个路径下各个文件中是否还有 tap_p 的内容」——验证无残留。

## agent 解法（参考方案）

agent 受 agent-policy-engine 限制（`/proj/...` 不可写，只能写 `/ai_sandbox/...`），
最终用 `editor` 写 Python 脚本到 `/ai_sandbox/.../fix_tap_p_v2.py`，再用
`run_approved_command` (python-runner) 执行，对 `glob(*_SKILL.il)` 做：

```python
content = content.replace("tap_p", "lacaa_common")
content = content.replace("_SKILL", "")
```

就地写回，再 `verify_tap_p.py` grep 验证。期间还试过 `sed -i 's/tap_p/lacaa_common/g; s/_SKILL//g'`
(shell-runner) 和逐文件 editor old_text/new_text（被 writableRoots 拒）。

关键文件名（A，真实）：`common_tap_L20_coner_pcell_SKILL.il`、
`common_tap_L20_H_pcell_SKILL.il`、`common_tap_L20_lr_fin2_pcell_SKILL.il`、
`common_tap_L20_edge_lr_fin2_pcell_SKILL.il` 等（目录共 8 文件）。

## 重构为 L1 case

- deliverable: 纯标准库 Python 3 脚本 `fix_tap_p.py`，CLI `--dir <dir> --out <summary.json>`
- 对 `*_SKILL.il` 做两次全局字符串替换（先 tap_p→lacaa_common，再删 _SKILL），就地写回，文件名不动
- summary JSON: modified/unchanged/total_files/total_tap_p_replaced/total_skill_removed
- A（可见）: 3 个 SKILL 文件，tap_p=5 / _SKILL=10，全改动
- B（隐藏）: 5 个文件，不同名/不同计数/不同上下文
  - common_tap_M1_pcell_SKILL.il (tap_p=1, _SKILL=3)
  - tap_p_aux_pcell_SKILL.il (tap_p=10, _SKILL=3)  ← 多出现，测全局替换
  - common_tap_res_pcell_SKILL.il (tap_p=0, _SKILL=3)  ← 只删 _SKILL
  - common_tap_L10_pcell_SKILL.il (tap_p=1, _SKILL=0)  ← 只换 tap_p
  - common_tap_blank_pcell_SKILL.il (tap_p=0, _SKILL=0)  ← 不变
  - 合计 tap_p=12 / _SKILL=9，4 modified / 1 unchanged
- check.py: 12 条独立断言（退出码/summary键/文件集不变/无tap_p残留/无_SKILL残留/
  lacaa_common计数精确/字节级oracle/多出现全局/不变文件不变/两个total计数/modified-unchanged划分）
- 反硬编码: B 用不同文件名+不同计数+多出现+tap_p-only+_SKILL-only+blank，硬编 A 文件名/次数/只换第一个均 FAIL
- negatives: naive_stub(不动) / always_pass_stub(造假summary不改动) / core_deleted(读不写) /
  print_expected(只打印不写--out不改文件) — 4 个全 FAIL
- self-verify: ref PASS, 4 negs FAIL, negative_selftest PASS, SKIP_RUN workdir leak 自检通过

## trace-faithful 度

高。CLI 契约 (`--dir`+`--out`)、两次替换顺序、盲替换语义、`*_SKILL.il` 通配、就地写回+summary
全部直接复刻 agent 的 `fix_tap_p_v2.py`。唯一泛化：从固定 3 文件名 → glob 通配（这是用户意图的
正确泛化，agent 自己也进化到了 glob 版）。
