# Contamination Check Infrastructure

> Created: 2026-12-01 | Author: data agent
> Eval sets: PyAether(158) + HumanEval(164) + MBPP(500) + GSM8K(1319) + MATH(546) + SWE-bench(2294) = 4981 tasks
> Method: word-level 13-gram hash fingerprint + entry_point (optional, default off)

## 1. Files

| File | Purpose |
|:--|:--|
| build_blacklist.py | Build 13-gram blacklist from eval sets |
| scan_contamination.py | Scan training data for n-gram overlap |
| blacklist_ngrams.json | 13-gram hash set (1,343,589 unique hashes) |
| blacklist_entry_points.txt | entry_point names (311, default unused) |
| blacklist_summary.json | Statistics summary |
| d1_scan_*.json | Per-source scan results |
| self_test_result.json | Self-test (scan eval set itself, expect 100% hit) |

## 2. Methodology

- Word-level 13-gram (per GPT-3 decontamination, Brown et al. 2020)
- Normalization: lowercase + whitespace collapse + strip
- Hash: SHA256 first 8 bytes -> uint64
- Entry_point matching OFF by default (common words like 'solution'/'search' cause false positives)

## 3. Verdicts

| Verdict | Threshold | Action |
|:--|:--|:--|
| CLEAN | 0 hits | Safe to use |
| WARNING | >0 hits, <=0.01% | Review manually |
| CONTAMINATED | >0.01% hits | Filter contaminated docs |

## 4. D1 Scan Results (Full Scan, 2026-12-01)

| Source | Docs | Contaminated | Rate | Verdict | Filtered? |
|:--|--:|--:|--:|:--|:--|
| AgentInstruct | 1,866 | 0 | 0.0000% | CLEAN | N/A |
| Magicoder | 75,197 | 80 | 0.1064% | CONTAMINATED | ✅ parquet_clean/ (75,117) |
| MetaMathQA | 789,992 | 3,090 | 0.3911% | CONTAMINATED | ✅ parquet_clean/ (786,902) |
| NuminaMath-CoT | 859,494 | 2,400 | 0.2792% | CONTAMINATED | ✅ parquet_clean/ (857,094) |
| CodeContests | 13,416 | 17 | 0.1267% | CONTAMINATED | ✅ parquet_clean/ (13,399) |
| OpenCodeReasoning | 735,255 | 3,646 | 0.4959% | CONTAMINATED | ✅ parquet_clean/ (731,609) |
| OpenMathInstruct-2 | 21,258,507 | 200,876 | 0.9449% | CONTAMINATED | ✅ parquet_clean/ (21,057,631) |
| AgentTrove | 1,568,412 | 58,713 | 3.7435% | CONTAMINATED | ✅ parquet_clean/ (1,509,699) |

> **Note**: Earlier sample scans (2000 docs) showed 0 hits for all sources, but full scans reveal
> real contamination. This demonstrates that small samples miss contamination — full scans are required.
> MetaMathQA (based on GSM8K/MATH) has the highest rate (0.39%), consistent with its training data origin.

### 5. Filtered Output Locations

| Source | Clean Dir | Original → Filtered | Removed |
|:--|:--|:--|:--|
| Magicoder | `/nas_user/.../Magicoder/parquet_clean/` | 75,197 → 75,117 | 80 |
| MetaMathQA | `/nas_user/.../MetaMathQA/parquet_clean/` | 789,992 → 786,902 | 3,090 |
| NuminaMath-CoT | `/nas_user/.../NuminaMath-CoT/parquet_clean/` | 859,494 → 857,094 | 2,400 |
| CodeContests | `/nas_user/.../CodeContests/parquet_clean/` | 13,416 → 13,399 | 17 |
| OpenMathInstruct-2 | `/nas_user/.../OpenMathInstruct-2/parquet_clean/` | 21,258,507 → 21,057,631 | 200,876 |
| OpenCodeReasoning | `/nas_user/.../OpenCodeReasoning/parquet_clean/` | 735,255 → 731,609 | 3,646 |
| AgentTrove | `/nas_user/.../AgentTrove/parquet_clean/` | 1,568,412 → 1,509,699 | 58,713 |

> Filtered parquet files use the same filenames as originals. Use `parquet_clean/` for all downstream
> tokenization and blend generation. Sources with CLEAN verdict (AgentInstruct) use original `parquet/`.
> **Progress**: ✅ **8/8 sources fully scanned + filtered** (2026-12-01 09:35 CST). All D1 sources have `parquet_clean/` ready for downstream tokenization.
