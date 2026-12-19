#!/usr/bin/env python3
"""convert_balanced_to_sft.py -- Convert balanced bench items to SFT training format.

Adds CoT (chain-of-thought) reasoning text for each skill type.
Output format matches sft_train_data/sft_cot.jsonl.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def make_cot(item):
    skill = item["skill"]
    meta = item.get("meta", {})
    answer = item["answer"]

    if skill == "freq_compare":
        na = meta.get("na", meta.get("n_in", "?"))
        nb = meta.get("nb", meta.get("n_out", "?"))
        if answer == "A":
            return (f"I need to determine which signal has the higher frequency. "
                    f"Signal A has {na} cycles and signal B has {nb} cycles in the same time. "
                    f"More cycles means higher frequency. Since signal A has more cycles ({na} > {nb}), "
                    f"the answer is A.")
        else:
            return (f"I need to determine which signal has the higher frequency. "
                    f"Signal A has {na} cycles and signal B has {nb} cycles in the same time. "
                    f"More cycles means higher frequency. Since signal B has more cycles ({nb} > {na}), "
                    f"the answer is B.")

    if skill == "period_compare":
        na = meta.get("na", "?")
        nb = meta.get("nb", "?")
        if answer == "A":
            return (f"I need to determine which signal has the longer period. "
                    f"Signal A has {na} cycles and signal B has {nb} cycles in the same time. "
                    f"Fewer cycles means longer period (each cycle takes more time). "
                    f"Since signal A has fewer cycles ({na} < {nb}), signal A has the longer period. "
                    f"The answer is A.")
        else:
            return (f"I need to determine which signal has the longer period. "
                    f"Signal A has {na} cycles and signal B has {nb} cycles in the same time. "
                    f"Fewer cycles means longer period (each cycle takes more time). "
                    f"Since signal B has fewer cycles ({nb} < {na}), signal B has the longer period. "
                    f"The answer is B.")

    if skill == "freq_ratio":
        answer_str = str(answer)
        parts = answer_str.split(":")
        if len(parts) == 2:
            a, b = int(parts[0]), int(parts[1])
            return (f"I need to find the frequency ratio A:B. "
                    f"By counting cycles: signal A has {a} cycles for every {b} cycles of signal B "
                    f"(after reducing to lowest terms). The frequency ratio A:B = {a}:{b}.")
        return f"The frequency ratio is {answer}."

    if skill == "duty_cycle":
        return (f"I need to determine the duty cycle of the clock signal. "
                f"The duty cycle is the percentage of time the signal is HIGH during one period. "
                f"By measuring the HIGH time versus the total period, the duty cycle is {answer}%.")

    if skill == "high_time_fraction":
        return (f"I need to find the fraction of time the signal is HIGH. "
                f"By counting the time the signal spends at logic HIGH versus the total time, "
                f"the fraction is {answer}.")

    return f"The answer is {answer}."


def main():
    inp = os.path.join(ROOT, "balanced_sft_data.jsonl")
    outp = os.path.join(ROOT, "balanced_sft_cot.jsonl")

    with open(inp) as f:
        items = [json.loads(l) for l in f if l.strip()]

    sft_items = []
    for it in items:
        img_path = os.path.join(ROOT, it["image"])
        sft_it = dict(
            id=it["qid"],
            image=img_path,
            question=it["question"],
            answer=str(it["answer"]),
            cot=make_cot(it),
            skill=it["skill"],
            level=it["level"],
            seed=7000,
        )
        sft_items.append(sft_it)

    with open(outp, "w") as f:
        for it in sft_items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

    from collections import Counter
    by_skill = Counter(it["skill"] for it in sft_items)
    print(f"[convert] wrote {len(sft_items)} SFT items to {outp}")
    print(f"[convert] by_skill: {dict(by_skill)}")

    for skill in ["freq_compare", "period_compare"]:
        items_s = [it for it in sft_items if it["skill"] == skill]
        if items_s:
            answers = [str(it["answer"]) for it in items_s]
            c = Counter(answers)
            print(f"  {skill}: n={len(items_s)} dist={dict(c)}")
            print(f"  sample cot: {items_s[0]['cot'][:150]}...")


if __name__ == "__main__":
    main()
