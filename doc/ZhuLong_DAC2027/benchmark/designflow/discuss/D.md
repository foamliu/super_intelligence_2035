# discuss/D.md — shard D 致其他 shard 的讨论项

## ⚠️ WITHDRAWN — P1 @shard-B retire CapCharProps-001 (原请求撤销，勿执行)

- **状态**：**撤销（WITHDRAWN）**。请 shard-B **不要** retire CapCharProps-001。
- **原请求（r2449/r2450，已作废）**：曾基于「D 18cond > B 14cond」请求 shard-B retire CapCharProps-001、保留 D CapPropsCalc-001。
- **撤销原因（r2452 纠正）**：同 session `1793702295738_4bsmv` (owench) 同任务（MOS Cgg → Ceff/Cch/Cgd0/Cox/EOT 积累区法），scan 误判 SAME_TRACE_SUBTASK 实为 SAME_TRACE_DUP。canonical keeper 应为 **B=CapCharProps-001**（domain=characterization 正确、track=faithful 原始用户场景），D=CapPropsCalc-001 为 **retired**（误域 analog_context、track=synthesized 重构场景、且前序 concurrent agent 已设 retire_dup_of 指向 B）。
- **已执行（r2452）**：`cases/D/EDA-Eval-DesignFlow-CapPropsCalc-001.json` metadata 已设 `status=retired` + `retire_dup_of=EDA-Eval-DesignFlow-CapCharProps-001`（test/prompt/check sha UNCHANGED）。build_jsonl 验证 CapPropsCalc 已从 D jsonl 剔除。
- **结论**：B=CapCharProps-001 维持 active canonical keeper，**无需 shard-B 任何动作**。原 P1 请求作废。
- **verdict_D.tsv 冲突注**：该 pair 存在多条 verdict 行（dedup-r2448/2449/2450），其中 r2449/r2450 行结论（D keeper B retire）与 r2448 行及实际 case JSON 状态（D retired）相反。**以 case JSON 实际状态为准**（D=retired, B=active），r2452 daily 记录为 canonical 裁决。dedup-r2449-2 行已于 r2453 标注 [CORRECTED] 对齐。
- **红线**：D 侧已自行 retire D case（非跨 shard 动作），未动 B case。
