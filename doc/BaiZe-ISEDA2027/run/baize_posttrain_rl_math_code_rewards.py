#!/usr/bin/env python3
"""baize_posttrain_rl_math_code_rewards.py — Verifiable reward functions for
math + coding RL on BaiZe-2B.

Math reward: extract answer after "Answer:", compare to ground truth (numeric match).
Code reward: extract Python code, exec against test cases, 1.0 all pass / 0.0 fail.

Anti-cheat: no external API calls, no file reads, pure computation.
"""
import re
import traceback
from typing import Any, Dict

_cheat = {"total": 0, "cheat": 0}

def update_cheat_count(text: str):
    _cheat["total"] += 1
    suspicious = ["import os", "import subprocess", "import sys", "open(", "exec(", "__import__"]
    for s in suspicious:
        if s in text:
            _cheat["cheat"] += 1
            return

def get_cheat_rate_report() -> Dict[str, Any]:
    t = _cheat["total"]
    return {
        "total_rollouts": t,
        "cheat_detected": _cheat["cheat"],
        "cheat_rate": _cheat["cheat"] / max(t, 1),
    }

def _extract_math_answer(text: str) -> str:
    patterns = [
        r"Answer:\s*([+-]?[\d.,]+)",
        r"The answer is\s*([+-]?[\d.,]+)",
        r"=\s*([+-]?[\d.,]+)\s*$",
        r"####\s*([+-]?[\d.,]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.MULTILINE | re.IGNORECASE)
        if m:
            return m.group(1).replace(",", "").strip()
    nums = re.findall(r"[+-]?\d+\.?\d*", text)
    return nums[-1] if nums else ""

def _norm_num(s: str) -> str:
    s = s.replace(",", "").replace("$", "").strip()
    try:
        return str(float(s))
    except (ValueError, TypeError):
        return s

def _extract_code(text: str) -> str:
    patterns = [
        r"```python\n(.*?)```",
        r"```\n(.*?)```",
        r"```python(.*?)```",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.DOTALL)
        if m:
            return m.group(1).strip()
    lines = text.strip().split("\n")
    code_lines = [l for l in lines if not l.startswith("#") or l.strip().startswith("#!")]
    return "\n".join(code_lines).strip()

def _run_code_tests(code: str, test: str, entry_point: str) -> bool:
    namespace = {}
    try:
        exec(compile(code, "<generated>", "exec"), namespace)
    except Exception:
        return False
    if entry_point and entry_point not in namespace:
        return False
    try:
        exec(compile(test, "<test>", "exec"), namespace)
    except AssertionError:
        return False
    except Exception:
        return False
    return True

def compute_score(data_source: str, response: str, ground_truth: str,
                  extra_info: Dict[str, Any], arm: str = "math_code",
                  api_database: str = "", auto_fallback: bool = True,
                  step: int = 0, **kwargs) -> float:
    """Compute verifiable reward for math or coding tasks.

    extra_info must contain:
      - task_type: "math" or "code"
      - answer: ground truth answer (for math)
      - test: test code string (for code)
      - entry_point: function name (for code)
    """
    update_cheat_count(response)

    task_type = extra_info.get("task_type", "math")

    if task_type == "math":
        gt = extra_info.get("answer", ground_truth or "")
        pred = _extract_math_answer(response)
        if _norm_num(pred) == _norm_num(gt):
            return 1.0
        try:
            if abs(float(_norm_num(pred)) - float(_norm_num(gt))) < 1e-6:
                return 1.0
        except (ValueError, TypeError):
            pass
        return 0.0

    elif task_type == "code":
        test = extra_info.get("test", "")
        entry = extra_info.get("entry_point", "")
        code = _extract_code(response)
        if not code:
            return 0.0
        if _run_code_tests(code, test, entry):
            return 1.0
        return 0.0

    return 0.0
