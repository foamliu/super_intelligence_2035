import json
import os

INPUT = "p6_merged_train_data/sft_merged.jsonl"
OUTPUT = "p6_merged_train_data/sft_merged_swift.jsonl"

n = 0
with open(INPUT) as f, open(OUTPUT, "w") as out:
    for line in f:
        rec = json.loads(line)
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": rec["image"]},
                    {"type": "text", "text": rec["question"]},
                ],
            },
            {
                "role": "assistant",
                "content": [{"type": "text", "text": rec["cot"]}],
            },
        ]
        out.write(json.dumps({"messages": messages}, ensure_ascii=False) + "\n")
        n += 1

print(f"Converted {n} records -> {OUTPUT}")
