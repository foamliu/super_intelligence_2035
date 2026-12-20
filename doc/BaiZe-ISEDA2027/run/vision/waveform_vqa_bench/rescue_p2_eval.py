#!/usr/bin/env python3
"""Rescue P2 eval results after old-code eval completes.

The running eval (PID3298830) uses old code without RUN_PREFIX fix,
so it writes P2 run2/run3/3run results to sft_p0_* paths, overwriting P0 data.

This script:
1. Copies sft_p0_run{2,3}_* and sft_p0_3run_* to sft_p2_r64_* (P2 results)
2. Restores P0 run{2,3}_* from /tmp/p0_backup_run23/
3. Restores P0 3run from P0 run1/2/3 (recompute aggregate)
4. Prints verification

Run AFTER eval (PID3298830) has completed all 3 runs.
"""
import json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKUP = "/tmp/p0_backup_run23"

SUFFIXES = ["pertask.json", "scored.json", "summary.json"]

def check_eval_done():
    """Check if all 3 P2 runs are complete by looking at sft_p0_run3_summary.json."""
    p = os.path.join(ROOT, "sft_p0_run3_summary.json")
    if not os.path.exists(p):
        return False, "sft_p0_run3_summary.json not found"
    # Check if it's P2 data (acc should match P2 run1 ~53%) or still P0 (acc ~65%)
    with open(p) as f:
        d = json.load(f)
    # P0 run3 was 65.0% (0.65). If overwritten by P2, acc will differ.
    acc = d['accuracy']
    if abs(acc - 0.65) < 0.001:
        return False, f"sft_p0_run3_summary.json still P0 data (acc={acc:.4f}), eval not complete"
    return True, f"run3 summary acc={acc:.4f} (overwritten by P2, eval done)"

def copy_file(src, dst):
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  {os.path.basename(src)} -> {os.path.basename(dst)}")
    else:
        print(f"  WARNING: {src} not found")

def main():
    done, msg = check_eval_done()
    print(f"Eval status: {msg}")
    if not done:
        print("Eval not complete yet. Aborting.")
        return 1

    print("\n=== Step 1: Copy P2 results from sft_p0_* to sft_p2_r64_* ===")
    for run_id in [2, 3]:
        for suffix in SUFFIXES:
            src = os.path.join(ROOT, f"sft_p0_run{run_id}_{suffix}")
            dst = os.path.join(ROOT, f"sft_p2_r64_run{run_id}_{suffix}")
            copy_file(src, dst)

    for suffix in ["pertask.json", "summary.json"]:
        src = os.path.join(ROOT, f"sft_p0_3run_{suffix}")
        dst = os.path.join(ROOT, f"sft_p2_r64_3run_{suffix}")
        copy_file(src, dst)

    print("\n=== Step 2: Restore P0 run{2,3} from backup ===")
    for run_id in [2, 3]:
        for suffix in SUFFIXES:
            src = os.path.join(BACKUP, f"sft_p0_run{run_id}_{suffix}")
            dst = os.path.join(ROOT, f"sft_p0_run{run_id}_{suffix}")
            copy_file(src, dst)

    print("\n=== Step 3: Recompute P0 3run aggregate from restored runs ===")
    # Aggregate per-question pass_rate across 3 runs for P0
    all_questions = {}
    for run_id in [1, 2, 3]:
        p = os.path.join(ROOT, f"sft_p0_run{run_id}_pertask.json")
        with open(p) as f:
            for line in f:
                line = line.strip()
                if line:
                    q = json.loads(line)
                    qid = q["qid"]
                    if qid not in all_questions:
                        all_questions[qid] = {"qid": qid, "pass_rate": 0.0, "n_runs": 0}
                    all_questions[qid]["pass_rate"] += q.get("pass_rate", 0.0)
                    all_questions[qid]["n_runs"] += 1

    for qid in all_questions:
        all_questions[qid]["pass_rate"] /= all_questions[qid]["n_runs"]

    pertask_list = sorted(all_questions.values(), key=lambda x: x["qid"])
    pertask_path = os.path.join(ROOT, "sft_p0_3run_pertask.json")
    with open(pertask_path, "w") as f:
        for q in pertask_list:
            f.write(json.dumps(q, ensure_ascii=False) + "\n")

    mean_acc = sum(q["pass_rate"] for q in pertask_list) / len(pertask_list)
    print(f"  P0 3run mean pass_rate = {mean_acc:.4f}")

    # P0 3run summary
    run_accs = []
    for run_id in [1, 2, 3]:
        with open(os.path.join(ROOT, f"sft_p0_run{run_id}_summary.json")) as f:
            run_accs.append(json.load(f)["accuracy"])

    import statistics
    summary = {
        "n": 120,
        "n_runs": 3,
        "run_accuracies": run_accs,
        "mean_accuracy": round(statistics.mean(run_accs), 4),
        "std_accuracy": round(statistics.stdev(run_accs), 4),
        "mean_pass_rate": round(mean_acc, 4),
    }
    with open(os.path.join(ROOT, "sft_p0_3run_summary.json"), "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"  P0 3run summary: mean={summary['mean_accuracy']:.4f} std={summary['std_accuracy']:.4f}")

    print("\n=== Step 4: Verification ===")
    for label, prefix in [("P0", "sft_p0"), ("P2", "sft_p2_r64")]:
        for run_id in [1, 2, 3]:
            p = os.path.join(ROOT, f"{prefix}_run{run_id}_summary.json")
            if os.path.exists(p):
                with open(p) as f:
                    d = json.load(f)
                print(f"  {label} run{run_id}: acc={d['accuracy']:.4f} ({d['n_correct']}/{d['n']})")

        p3 = os.path.join(ROOT, f"{prefix}_3run_summary.json")
        if os.path.exists(p3):
            with open(p3) as f:
                d = json.load(f)
            print(f"  {label} 3run: mean={d.get('mean_accuracy', 'N/A')}")

    print("\n=== Rescue complete! Now run: ===")
    print("  python p2_vs_p0_mcnemar.py")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
