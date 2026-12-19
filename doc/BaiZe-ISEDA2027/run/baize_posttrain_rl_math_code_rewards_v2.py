#!/usr/bin/env python3
"""baize_posttrain_rl_math_code_rewards_v2.py — verifiable rewards v2 (adds LaTeX).

Same as baize_posttrain_rl_math_code_rewards.py, plus MATH support:
  - math / answer_format=="numeric": numeric match (GSM8K "#### N")
  - math / answer_format=="latex":  extract \\boxed{...} from response,
    compare to ground-truth LaTeX via sympy (numeric/frac/sqrt) with
    normalized string fallback (tuples / intervals / multi-answer).

Anti-cheat: no external API, no file read, pure computation.
"""
import re
import subprocess
import sys
import traceback
from typing import Any, Dict

_CODE_TIMEOUT = 10.0

try:
    import sympy
    _HAS_SYMPY = True
except Exception:
    _HAS_SYMPY = False

_cheat = {"total": 0, "cheat": 0}


def update_cheat_count(text: str):
    _cheat["total"] += 1
    suspicious = ["import os", "import subprocess", "import sys", "open(",
                  "exec(", "__import__", "requests.", "urllib", "http://"]
    for s in suspicious:
        if s in text:
            _cheat["cheat"] += 1
            return


def get_cheat_rate_report() -> Dict[str, Any]:
    t = _cheat["total"]
    return {"total_rollouts": t, "cheat_detected": _cheat["cheat"],
            "cheat_rate": _cheat["cheat"] / max(t, 1)}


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
    patterns = [r"```python\n(.*?)```", r"```\n(.*?)```", r"```python(.*?)```"]
    for pat in patterns:
        m = re.search(pat, text, re.DOTALL)
        if m:
            return m.group(1).strip()
    return text.strip()


def _run_code_tests(code: str, test: str, entry_point: str) -> bool:
    script = code + "\n" + test
    try:
        proc = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True, timeout=_CODE_TIMEOUT,
        )
        return proc.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return False


def _extract_boxed(text: str) -> str:
    i = text.rfind("\\boxed{")
    if i < 0:
        return ""
    i += len("\\boxed{")
    depth = 1
    j = i
    while j < len(text) and depth > 0:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
        j += 1
    return text[i:j - 1].strip() if depth == 0 else ""


def _latex_to_sympy(s: str) -> str:
    """Best-effort LaTeX -> sympy-parseable string. Not full LaTeX grammar."""
    s = s.replace("\\left", "").replace("\\right", "")
    s = s.replace("\\,", "").replace("\\!", "").replace("\\;", "")
    s = s.replace("\\:", "").replace("\\ ", " ")
    s = s.replace("\\times", "*").replace("\\cdot", "*")
    s = s.replace("\\div", "/")
    s = s.replace("\\pi", "pi").replace("\\infty", "oo")
    s = s.replace("\\text{", "").replace("\\}", "}")
    s = s.replace("\\%", "%")
    # strip \text{...} and \mathrm{...} and \textbf{...}
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathrm\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\textbf\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
    s = re.sub(r"\\sqrt\[([^\]]*)\]\{([^{}]*)\}", r"(\2)**(1/(\1))", s)
    s = s.replace("\\", "")
    return s.strip()


def _latex_equal(a: str, b: str) -> bool:
    a = a.strip().strip("$").strip()
    b = b.strip().strip("$").strip()
    if not a or not b:
        return False
    if a == b:
        return True
    if _HAS_SYMPY:
        try:
            sa = sympy.sympify(_latex_to_sympy(a))
            sb = sympy.sympify(_latex_to_sympy(b))
            if sympy.simplify(sa - sb) == 0:
                return True
        except Exception:
            pass
    # numeric fallback
    try:
        if abs(float(_norm_num(a)) - float(_norm_num(b))) < 1e-6:
            return True
    except (ValueError, TypeError):
        pass
    return False


def compute_score(data_source: str, response: str, ground_truth: str,
                  extra_info: Dict[str, Any], arm: str = "math_code",
                  api_database: str = "", auto_fallback: bool = True,
                  step: int = 0, **kwargs) -> float:
    update_cheat_count(response)

    task_type = extra_info.get("task_type", "math")
    fmt = extra_info.get("answer_format", "numeric")

    if task_type == "math":
        gt = extra_info.get("answer", ground_truth or "")
        if fmt == "latex":
            pred = _extract_boxed(response)
            if not pred:
                return 0.0
            return 1.0 if _latex_equal(pred, gt) else 0.0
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
        return 1.0 if _run_code_tests(code, test, entry) else 0.0

    return 0.0
