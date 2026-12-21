#!/usr/bin/env python3
"""baize_posttrain_sft_coldstart_data.py — Generate SFT cold-start data for BaiZe-2B.

Teaches the base model:
  - Math: step-by-step reasoning + \\boxed{answer} format
  - Code: ```python ... ``` executable code format

Goal: cold-start instruction following + output format, NOT benchmark performance.
Data is synthetically generated (no external downloads needed).
EDA-Eval-PyAether 158 tasks are NOT used (pollution isolation红线).
"""
from __future__ import annotations

import json
import random
import math
from typing import List, Dict


def gen_math_problems(n: int = 500) -> List[Dict[str, str]]:
    """Generate math word problems with step-by-step solutions."""
    problems = []
    rng = random.Random(42)

    templates = [
        # Addition/subtraction
        lambda: _gen_arith("add", rng),
        lambda: _gen_arith("sub", rng),
        lambda: _gen_arith("mul", rng),
        lambda: _gen_arith("div", rng),
        # Multi-step
        lambda: _gen_multistep(rng),
        # Percentage
        lambda: _gen_percentage(rng),
        # Geometry
        lambda: _gen_geometry(rng),
        # Rate/speed
        lambda: _gen_rate(rng),
        # Algebra
        lambda: _gen_algebra(rng),
    ]

    for _ in range(n):
        tpl = rng.choice(templates)
        prob = tpl()
        if prob:
            problems.append(prob)
    return problems


def _gen_arith(op: str, rng: random.Random) -> Dict[str, str]:
    a = rng.randint(10, 999)
    b = rng.randint(2, 99)
    if op == "add":
        result = a + b
        q = f"Calculate {a} + {b}."
        sol = f"Adding the two numbers:\n{a} + {b} = {result}\nThe answer is {result}."
    elif op == "sub":
        b2 = min(b, a)
        result = a - b2
        q = f"Calculate {a} - {b2}."
        sol = f"Subtracting:\n{a} - {b2} = {result}\nThe answer is {result}."
    elif op == "mul":
        a2 = rng.randint(3, 50)
        b2 = rng.randint(3, 50)
        result = a2 * b2
        q = f"Calculate {a2} × {b2}."
        sol = f"Multiplying:\n{a2} × {b2} = {result}\nThe answer is {result}."
    else:  # div
        b2 = rng.randint(2, 20)
        a2 = b2 * rng.randint(2, 50)
        result = a2 // b2
        q = f"Calculate {a2} ÷ {b2}."
        sol = f"Dividing:\n{a2} ÷ {b2} = {result}\nThe answer is {result}."
    return {"question": q, "solution": sol, "answer": str(result)}


def _gen_multistep(rng: random.Random) -> Dict[str, str]:
    """Multi-step word problem."""
    n_items = rng.randint(3, 15)
    price = rng.randint(5, 50)
    discount = rng.randint(1, min(20, n_items * price // 10))
    subtotal = n_items * price
    total = subtotal - discount
    q = f"A store sells notebooks for ${price} each. A student buys {n_items} notebooks and gets a ${discount} discount. How much does the student pay in total?"
    sol = (
        f"First, calculate the subtotal:\n"
        f"{n_items} notebooks × ${price} = ${subtotal}\n\n"
        f"Then subtract the discount:\n"
        f"${subtotal} - ${discount} = ${total}\n\n"
        f"The student pays ${total} in total."
    )
    return {"question": q, "solution": sol, "answer": str(total)}


def _gen_percentage(rng: random.Random) -> Dict[str, str]:
    total = rng.randint(200, 5000)
    pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80, 90])
    result = total * pct // 100
    q = f"A store has {total} items in stock. {pct}% of them are on sale. How many items are on sale?"
    sol = (
        f"To find {pct}% of {total}:\n"
        f"{pct}% = {pct}/100 = 0.{pct:02d}\n"
        f"{total} × 0.{pct:02d} = {result}\n\n"
        f"{result} items are on sale."
    )
    return {"question": q, "solution": sol, "answer": str(result)}


def _gen_geometry(rng: random.Random) -> Dict[str, str]:
    shape = rng.choice(["rect", "circle", "tri"])
    if shape == "rect":
        l = rng.randint(3, 20)
        w = rng.randint(2, 15)
        area = l * w
        q = f"A rectangle has length {l} cm and width {w} cm. What is its area?"
        sol = f"Area of rectangle = length × width\n{l} × {w} = {area}\nThe area is {area} cm²."
        return {"question": q, "solution": sol, "answer": str(area)}
    elif shape == "circle":
        r = rng.randint(3, 20)
        area = round(math.pi * r * r, 2)
        q = f"A circle has radius {r} cm. What is its area? (Use π ≈ 3.14159)"
        sol = f"Area of circle = π × r²\nr = {r}\nr² = {r*r}\nπ × {r*r} ≈ {area}\nThe area is approximately {area} cm²."
        return {"question": q, "solution": sol, "answer": str(area)}
    else:
        b = rng.randint(3, 20)
        h = rng.randint(3, 20)
        area = b * h // 2
        q = f"A triangle has base {b} cm and height {h} cm. What is its area?"
        sol = f"Area of triangle = (base × height) / 2\n({b} × {h}) / 2 = {area}\nThe area is {area} cm²."
        return {"question": q, "solution": sol, "answer": str(area)}


def _gen_rate(rng: random.Random) -> Dict[str, str]:
    speed = rng.randint(40, 120)
    time_h = rng.choice([1, 2, 3, 4, 5])
    dist = speed * time_h
    q = f"A car travels at a constant speed of {speed} km/h for {time_h} hours. How far does it travel?"
    sol = f"Distance = speed × time\n{speed} km/h × {time_h} h = {dist} km\nThe car travels {dist} km."
    return {"question": q, "solution": sol, "answer": str(dist)}


def _gen_algebra(rng: random.Random) -> Dict[str, str]:
    x = rng.randint(2, 20)
    a = rng.randint(2, 10)
    b = rng.randint(1, 50)
    c = a * x + b
    q = f"Solve for x: {a}x + {b} = {c}"
    sol = (
        f"Subtract {b} from both sides:\n"
        f"{a}x = {c - b}\n\n"
        f"Divide both sides by {a}:\n"
        f"x = {c - b} / {a} = {x}\n\n"
        f"x = {x}"
    )
    return {"question": q, "solution": sol, "answer": str(x)}


def gen_code_problems(n: int = 500) -> List[Dict[str, str]]:
    """Generate simple coding problems with Python solutions."""
    problems = []
    rng = random.Random(123)

    templates = [
        lambda: _gen_code_arith(rng),
        lambda: _gen_code_string(rng),
        lambda: _gen_code_list(rng),
        lambda: _gen_code_func(rng),
        lambda: _gen_code_conditional(rng),
        lambda: _gen_code_loop(rng),
    ]

    for _ in range(n):
        tpl = rng.choice(templates)
        prob = tpl()
        if prob:
            problems.append(prob)
    return problems


def _gen_code_arith(rng: random.Random) -> Dict[str, str]:
    a = rng.randint(1, 100)
    b = rng.randint(1, 100)
    op = rng.choice(["+", "-", "*"])
    q = f"Write a Python function that takes two integers and returns their {op} result."
    code = f"""def compute(a: int, b: int) -> int:
    return a {op} b"""
    sol = f"Here is a Python function that computes the {op} operation:\n\n```python\n{code}\n```\n\nThis function takes two integers `a` and `b` and returns `a {op} b`."
    return {"question": q, "solution": sol, "code": code}


def _gen_code_string(rng: random.Random) -> Dict[str, str]:
    ops = [
        ("reverse", "reverses a string",
         "def reverse_string(s: str) -> str:\n    return s[::-1]"),
        ("upper", "converts a string to uppercase",
         "def to_upper(s: str) -> str:\n    return s.upper()"),
        ("length", "returns the length of a string",
         "def string_length(s: str) -> int:\n    return len(s)"),
        ("count_vowels", "counts vowels in a string",
         "def count_vowels(s: str) -> int:\n    vowels = 'aeiouAEIOU'\n    return sum(1 for c in s if c in vowels)"),
    ]
    name, desc, code = rng.choice(ops)
    q = f"Write a Python function that {desc}."
    sol = f"Here is a Python function that {desc}:\n\n```python\n{code}\n```"
    return {"question": q, "solution": sol, "code": code}


def _gen_code_list(rng: random.Random) -> Dict[str, str]:
    ops = [
        ("sum_list", "returns the sum of a list of numbers",
         "def sum_list(nums: list) -> int:\n    return sum(nums)"),
        ("max_val", "finds the maximum value in a list",
         "def find_max(nums: list) -> int:\n    return max(nums)"),
        ("sort_list", "sorts a list in ascending order",
         "def sort_list(nums: list) -> list:\n    return sorted(nums)"),
        ("filter_even", "filters even numbers from a list",
         "def filter_even(nums: list) -> list:\n    return [n for n in nums if n % 2 == 0]"),
    ]
    name, desc, code = rng.choice(ops)
    q = f"Write a Python function that {desc}."
    sol = f"Here is a Python function that {desc}:\n\n```python\n{code}\n```"
    return {"question": q, "solution": sol, "code": code}


def _gen_code_func(rng: random.Random) -> Dict[str, str]:
    funcs = [
        ("is_prime", "checks if a number is prime",
         "def is_prime(n: int) -> bool:\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5) + 1):\n        if n % i == 0:\n            return False\n    return True"),
        ("factorial", "computes the factorial of a non-negative integer",
         "def factorial(n: int) -> int:\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)"),
        ("fibonacci", "returns the n-th Fibonacci number",
         "def fibonacci(n: int) -> int:\n    if n <= 1:\n        return n\n    a, b = 0, 1\n    for _ in range(n - 1):\n        a, b = b, a + b\n    return b"),
        ("gcd", "computes the greatest common divisor of two numbers",
         "def gcd(a: int, b: int) -> int:\n    while b:\n        a, b = b, a % b\n    return a"),
    ]
    name, desc, code = rng.choice(funcs)
    q = f"Write a Python function that {desc}."
    sol = f"Here is a Python function that {desc}:\n\n```python\n{code}\n```"
    return {"question": q, "solution": sol, "code": code}


def _gen_code_conditional(rng: random.Random) -> Dict[str, str]:
    q = "Write a Python function that classifies a number as positive, negative, or zero."
    code = """def classify_number(n: int) -> str:
    if n > 0:
        return "positive"
    elif n < 0:
        return "negative"
    else:
        return "zero\""""
    sol = f"Here is a Python function that classifies a number:\n\n```python\n{code}\n```"
    return {"question": q, "solution": sol, "code": code}


def _gen_code_loop(rng: random.Random) -> Dict[str, str]:
    n = rng.randint(5, 20)
    q = f"Write a Python function that prints numbers from 1 to {n}."
    code = f"""def print_numbers():
    for i in range(1, {n + 1}):
        print(i)"""
    sol = f"Here is a Python function that prints numbers from 1 to {n}:\n\n```python\n{code}\n```"
    return {"question": q, "solution": sol, "code": code}


def build_sft_jsonl(math_n: int = 500, code_n: int = 500, output_path: str = "sft_coldstart_data.jsonl"):
    """Build SFT data in chat format and save as JSONL."""
    math_probs = gen_math_problems(math_n)
    code_probs = gen_code_problems(code_n)

    records = []

    for prob in math_probs:
        user_msg = f"Solve the following math problem step by step.\n\n{prob['question']}"
        assistant_msg = f"{prob['solution']}\n\n\\boxed{{{prob['answer']}}}"
        records.append({
            "messages": [
                {"role": "user", "content": user_msg},
                {"role": "assistant", "content": assistant_msg},
            ],
            "type": "math",
        })

    for prob in code_probs:
        user_msg = f"{prob['question']}"
        assistant_msg = prob["solution"]
        records.append({
            "messages": [
                {"role": "user", "content": user_msg},
                {"role": "assistant", "content": assistant_msg},
            ],
            "type": "code",
        })

    random.shuffle(records)

    with open(output_path, "w") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Generated {len(records)} SFT records ({len(math_probs)} math + {len(code_probs)} code)")
    print(f"Saved to {output_path}")
    return records


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "sft_coldstart_data.jsonl"
    math_n = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    code_n = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    build_sft_jsonl(math_n, code_n, out)
