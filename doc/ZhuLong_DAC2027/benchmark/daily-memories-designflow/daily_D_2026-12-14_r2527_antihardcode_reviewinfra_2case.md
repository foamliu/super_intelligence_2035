# daily_D_2026-12-14_r2527 — §4.4 REVIEW-INFRA 2 条收口

> 归档自 MEMORY_DESIGNFLOW_D.md r2527 流水（2026-12-14）。原文已从 MEMORY 移出以释体积，本文件为完整留存。

## r2527 流水原文

§4.4 REVIEW-INFRA 2 条收口, 均 selftest-infra 非 anti-hardcode hole, 2026-12-14。

1. CompressNetlist-001 negative_selftest 重写[stage temp workdir 从 assets hidden/ 拷 + 5 fakes 重设计];
2. SpfRccShieldDiff-001 setup_workdir bsrc 硬编码前缀缺失→本地派生.

两 case REF PASS+neg全FAIL, check.py 零改, test field synced.
audit 2 行 REVIEW-INFRA→RESOLVED-r2527, 开放 REVIEW 19→17.
.75 infra-block r66.

详见 git 历史 r2527。
