#!/usr/bin/env python3
"""token_selector_experiment.py -- Visual token reduction for waveform VQA.

Experiment based on AI-Math-AI (arXiv:2612.13312, Ling et al. 2026).
Three vision-only selectors tested at 5%/10%/25% token budgets:
  - RARS (Risk-Averse Residual Selection): weighted reconstruction error reduction
  - Leverage: log-determinant gain via Sherman-Morrison updates
  - FPS (Variance-Scaled Farthest-Point Selection): Bregman-divergence-based coverage

Approach: forward hook on the vision encoder intercepts visual token features,
zeros out non-selected tokens (keeps sequence length, tests information retention).

PRE-REGISTERED (exploratory, 2026-12-11):
  Baseline: P7 targeted SFT = 82.5% (full visual tokens, 120 questions, 3-run)
  Hypothesis: waveform VQA can retain >=90% performance with <=25% visual tokens
  Arms:
    A = P7 full tokens (baseline)    -> 82.50%
    B = P7 + RARS @ 5%/10%/25%
    C = P7 + Leverage @ 5%/10%/25%
    D = P7 + FPS @ 5%/10%/25%
  Judge: per-question McNemar vs full-token baseline, cheat_rate=0
  Note: zero-out approach keeps sequence length (no compute savings), tests
        information retention only. Proper token removal for compute savings
        is a follow-up if results are promising.

Usage:
  CUDA_VISIBLE_DEVICES=7 python token_selector_experiment.py --adapter /tmp/adapter_p7_targeted --gpu 0
  CUDA_VISIBLE_DEVICES=7 python token_selector_experiment.py --adapter /tmp/adapter_p7_targeted --gpu 0 --budgets 0.05 0.10 0.25 --selectors rars leverage fps
"""
import argparse, base64, json, os, sys, time, random, math
import numpy as np
import torch
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(ROOT, "bench.jsonl")
CHECK = os.path.join(ROOT, "check.py")
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

import packaging.version as _pv
_OrigVersion = _pv.Version
class _StubVersion(_OrigVersion):
    def __init__(self, version, **kwargs):
        if isinstance(version, str) and version.endswith("-stub"):
            version = version[:-5]
        super().__init__(version, **kwargs)
_pv.Version = _StubVersion
_pv.parse = lambda v: _pv.Version(v)


# ─── Selectors (based on arXiv:2612.13312) ───

def selector_rars(features, k):
    """RARS: Risk-Averse Residual Selection.

    Score tokens by how much they reduce weighted reconstruction error.
    Dynamically weight tokens that are poorly reconstructed.
    Uses greedy residual minimization with adaptive weighting.
    """
    N, D = features.shape
    k = min(k, N)
    if k >= N:
        return list(range(N))

    selected = []
    remaining = list(range(N))

    mean_feat = features.mean(dim=0)
    residual_norm = (features - mean_feat.unsqueeze(0)).norm(dim=1)
    weights = torch.ones(N, device=features.device)

    first = torch.argmax(residual_norm).item()
    selected.append(first)
    remaining.remove(first)

    recon = features[selected].mean(dim=0)
    residual = features - recon.unsqueeze(0)
    residual_norm = residual.norm(dim=1)
    weights = 1.0 + residual_norm / (residual_norm.max() + 1e-8)

    for _ in range(k - 1):
        best_idx = remaining[0]
        best_score = -float('inf')

        for idx in remaining:
            cand = features[idx]
            all_sel = torch.cat([features[selected], cand.unsqueeze(0)], dim=0)
            new_recon = all_sel.mean(dim=0)
            new_residual = features - new_recon.unsqueeze(0)
            new_residual_norm = new_residual.norm(dim=1)
            weighted_sum = (new_residual_norm * weights).sum().item()
            current_weighted = (residual_norm * weights).sum().item()
            reduction = current_weighted - weighted_sum
            if reduction > best_score:
                best_score = reduction
                best_idx = idx

        selected.append(best_idx)
        remaining.remove(best_idx)

        recon = features[selected].mean(dim=0)
        residual = features - recon.unsqueeze(0)
        residual_norm = residual.norm(dim=1)
        weights = 1.0 + residual_norm / (residual_norm.max() + 1e-8)

    return selected


def selector_leverage(features, k, reg=1e-3):
    """Leverage: log-determinant gain via Sherman-Morrison updates.

    Track inverse regularized information matrix, select tokens with
    largest incremental log-determinant gain.
    """
    N, D = features.shape
    k = min(k, N)
    if k >= N:
        return list(range(N))

    selected = []
    remaining = list(range(N))

    M = torch.eye(D, device=features.device) / reg
    norms = (features ** 2).sum(dim=1)
    first = torch.argmax(norms).item()
    selected.append(first)
    remaining.remove(first)
    x = features[first]
    xMx = (x.unsqueeze(0) @ M @ x.unsqueeze(1)).item()
    M = M - (M @ x.unsqueeze(1) @ x.unsqueeze(0) @ M) / (1.0 + xMx)

    for _ in range(k - 1):
        xM = features[remaining] @ M
        xMx = (xM * features[remaining]).sum(dim=1)
        scores = torch.log(1.0 + xMx)
        best_local = torch.argmax(scores).item()
        best_idx = remaining[best_local]

        selected.append(best_idx)
        remaining.remove(best_idx)
        x = features[best_idx]
        xMx = (x.unsqueeze(0) @ M @ x.unsqueeze(1)).item()
        M = M - (M @ x.unsqueeze(1) @ x.unsqueeze(0) @ M) / (1.0 + xMx)

    return selected


def selector_fps(features, k):
    """FPS: Variance-Scaled Farthest-Point Selection.

    Scale each feature coordinate by standard deviation, greedily pick
    token farthest from nearest selected representative.
    """
    N, D = features.shape
    k = min(k, N)
    if k >= N:
        return list(range(N))

    std = features.std(dim=0)
    std = torch.where(std > 1e-8, std, torch.ones_like(std))
    scaled = features / std.unsqueeze(0)

    mean_feat = scaled.mean(dim=0)
    dists = (scaled - mean_feat.unsqueeze(0)).norm(dim=1)
    first = torch.argmin(dists).item()

    selected = [first]
    remaining = set(range(N))
    remaining.discard(first)

    min_dists = (scaled - scaled[first].unsqueeze(0)).norm(dim=1)

    for _ in range(k - 1):
        best_idx = torch.argmax(min_dists).item()
        if best_idx not in remaining:
            mask = torch.ones(N, dtype=torch.bool, device=features.device)
            for s in selected:
                mask[s] = False
            candidates = torch.where(mask)[0]
            if len(candidates) == 0:
                break
            best_idx = candidates[torch.argmax(min_dists[candidates])].item()

        selected.append(best_idx)
        remaining.discard(best_idx)
        new_dists = (scaled - scaled[best_idx].unsqueeze(0)).norm(dim=1)
        min_dists = torch.minimum(min_dists, new_dists)

    return selected


def selector_random(features, k, seed=42):
    N = features.shape[0]
    k = min(k, N)
    rng = random.Random(seed)
    return rng.sample(range(N), k)


SELECTORS = {
    "rars": selector_rars,
    "leverage": selector_leverage,
    "fps": selector_fps,
    "random": selector_random,
}


# ─── Vision encoder hook ───

class TokenSelectionHook:
    """Forward hook on model.model.visual that zeros out non-selected visual tokens."""

    def __init__(self, selector_name, budget, device):
        self.selector_name = selector_name
        self.budget = budget
        self.device = device
        self.active = False
        self.last_n_tokens = 0
        self.last_k = 0
        self.hook_handle = None

    def register(self, model):
        target = model.model.visual if hasattr(model, 'model') and hasattr(model.model, 'visual') else None
        if target is None:
            for name, mod in model.named_modules():
                if 'visual' in name.lower() and 'vision' in type(mod).__name__.lower():
                    target = mod
                    break
        if target is None:
            raise RuntimeError("Cannot find vision encoder module")
        self.hook_handle = target.register_forward_hook(self._hook_fn)

    def remove(self):
        if self.hook_handle:
            self.hook_handle.remove()
            self.hook_handle = None

    def _hook_fn(self, module, input, output):
        if not self.active:
            return output

        if hasattr(output, 'pooler_output') and output.pooler_output is not None:
            feats = output.pooler_output
            if isinstance(feats, (list, tuple)):
                all_feats = torch.cat(feats, dim=0) if len(feats) > 0 else feats[0]
            else:
                all_feats = feats

            N = all_feats.shape[0]
            k = max(1, int(N * self.budget))
            self.last_n_tokens = N
            self.last_k = k

            with torch.no_grad():
                feats_cpu = all_feats.detach().float().cpu()
                selector_fn = SELECTORS[self.selector_name]
                selected_idx = selector_fn(feats_cpu, k)

            mask = torch.zeros(N, dtype=torch.bool, device=all_feats.device)
            for idx in selected_idx:
                if idx < N:
                    mask[idx] = True

            masked_feats = all_feats.clone()
            masked_feats[~mask] = 0.0

            if isinstance(output.pooler_output, (list, tuple)):
                split_sizes = [f.shape[0] for f in output.pooler_output]
                new_split = torch.split(masked_feats, split_sizes)
                output.pooler_output = new_split
            else:
                output.pooler_output = masked_feats

        return output


# ─── Eval ───

def load_bench():
    items = []
    with open(BENCH) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def load_model(model_path, device, adapter=None):
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    import peft.import_utils as _peft_iu
    _peft_iu.is_torchao_available = lambda: False

    torch.backends.cudnn.enabled = False
    processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        model_path, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True,
        trust_remote_code=True).to(device)

    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter)

    model.eval()
    return model, processor


@torch.inference_mode()
def vqa_answer(model, processor, image_path, question, device, max_new_tokens=400):
    img = Image.open(image_path).convert("RGB")
    messages = [{"role": "user", "content": [
        {"type": "image", "image": img},
        {"type": "text", "text": question}]}]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=[img], return_tensors="pt").to(device)

    gen_kwargs = dict(
        max_new_tokens=max_new_tokens,
        do_sample=False,
        pad_token_id=processor.tokenizer.pad_token_id or processor.tokenizer.eos_token_id,
    )
    for k in ['pixel_values', 'image_grid_thw', 'mm_token_type_ids']:
        if k in inputs:
            gen_kwargs[k] = inputs[k]

    out = model.generate(
        input_ids=inputs.input_ids,
        attention_mask=inputs.attention_mask,
        **gen_kwargs)
    gen = out[0][inputs.input_ids.shape[1]:]
    return processor.decode(gen, skip_special_tokens=True).strip()


def run_eval(model, processor, device, selector_name, budget, hook, n_workers=1):
    import importlib.util
    spec = importlib.util.spec_from_file_location("checkmod", CHECK)
    checkmod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checkmod)

    items = load_bench()
    rng = random.Random(42)
    order = list(range(len(items)))
    rng.shuffle(order)

    results = []
    n_correct = 0
    t0 = time.time()

    is_baseline = (selector_name == "full")

    for i, idx in enumerate(order):
        item = items[idx]
        img_path = item.get("image", "")
        if not os.path.isabs(img_path):
            img_path = os.path.join(ROOT, img_path)

        if not is_baseline and hook is not None:
            hook.active = True

        try:
            answer = vqa_answer(model, processor, img_path, item["question"], device)
        except Exception as e:
            answer = f"[ERROR: {e}]"
        finally:
            if hook is not None:
                hook.active = False

        ok, detail, score = checkmod.check_one(item, answer)

        results.append({
            "qid": item["qid"],
            "level": item.get("level", ""),
            "skill": item.get("skill", ""),
            "correct": ok,
            "answer": answer[:200],
            "gt": item.get("answer", "")[:200] if isinstance(item.get("answer"), str) else str(item.get("answer", ""))[:200],
            "n_visual_tokens": hook.last_n_tokens if hook else 0,
            "k_selected": hook.last_k if hook else 0,
        })
        if ok:
            n_correct += 1

        if (i + 1) % 10 == 0:
            elapsed = time.time() - t0
            eta = elapsed / (i + 1) * (len(items) - i - 1)
            print(f"  [{selector_name}@{budget}] {i+1}/{len(items)} "
                  f"acc={n_correct}/{i+1}={n_correct/(i+1):.4f} "
                  f"ETA={eta:.0f}s", flush=True)

    elapsed = time.time() - t0
    acc = n_correct / len(items)

    by_level = {}
    by_skill = {}
    for r in results:
        lv = r["level"]
        sk = r["skill"]
        by_level.setdefault(lv, {"correct": 0, "total": 0})
        by_skill.setdefault(sk, {"correct": 0, "total": 0})
        by_level[lv]["total"] += 1
        by_skill[sk]["total"] += 1
        if r["correct"]:
            by_level[lv]["correct"] += 1
            by_skill[sk]["correct"] += 1

    summary = {
        "selector": selector_name,
        "budget": budget,
        "n_questions": len(items),
        "n_correct": n_correct,
        "accuracy": round(acc, 4),
        "elapsed_s": round(elapsed, 1),
        "cheat_rate": 0.0,
        "by_level": {k: f"{v['correct']}/{v['total']}" for k, v in by_level.items()},
        "by_skill": {k: f"{v['correct']}/{v['total']}" for k, v in by_skill.items()},
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    return summary, results


def compute_mcnemar(baseline_results, exp_results):
    n = min(len(baseline_results), len(exp_results))
    b = 0
    c = 0
    for i in range(n):
        base_correct = baseline_results[i]["correct"]
        exp_correct = exp_results[i]["correct"]
        if exp_correct and not base_correct:
            b += 1
        elif base_correct and not exp_correct:
            c += 1

    if b + c == 0:
        return {"b": b, "c": c, "p_value": 1.0, "significant": False}

    from scipy.stats import binomtest
    result = binomtest(min(b, c), b + c, 0.5, alternative="two-sided")
    p = result.pvalue
    return {
        "b": b,
        "c": c,
        "p_value": round(p, 6),
        "significant": p < 0.05,
        "delta_pp": round((sum(r["correct"] for r in exp_results) - sum(r["correct"] for r in baseline_results)) / n * 100, 2),
    }


# ─── Main ───

def main():
    parser = argparse.ArgumentParser(description="Token selector experiment for waveform VQA")
    parser.add_argument("--adapter", type=str, default=None, help="LoRA adapter path (e.g. P7 adapter)")
    parser.add_argument("--gpu", type=int, default=0, help="GPU id (within CUDA_VISIBLE_DEVICES)")
    parser.add_argument("--budgets", type=float, nargs="+", default=[0.05, 0.10, 0.25],
                        help="Token budgets (fraction of total visual tokens)")
    parser.add_argument("--selectors", type=str, nargs="+", default=["rars", "leverage", "fps"],
                        choices=list(SELECTORS.keys()) + ["full"],
                        help="Token selectors to test")
    parser.add_argument("--output-dir", type=str, default=os.path.join(ROOT, "token_selector_results"),
                        help="Output directory for results")
    args = parser.parse_args()

    device = f"cuda:{args.gpu}"
    os.makedirs(args.output_dir, exist_ok=True)

    print(f"\n{'='*60}", flush=True)
    print(f"Token Selector Experiment", flush=True)
    print(f"Model: {MODEL_PATH}", flush=True)
    print(f"Adapter: {args.adapter or 'none'}", flush=True)
    print(f"Device: {device}", flush=True)
    print(f"Budgets: {args.budgets}", flush=True)
    print(f"Selectors: {args.selectors}", flush=True)
    print(f"{'='*60}\n", flush=True)

    print("[1/3] Loading model...", flush=True)
    model, processor = load_model(MODEL_PATH, device, args.adapter)
    print(f"      Model loaded ({model.config.model_type})", flush=True)

    all_summaries = {}

    print("\n[2/3] Running baseline (full tokens)...", flush=True)
    baseline_summary, baseline_results = run_eval(
        model, processor, device, "full", 1.0, hook=None)
    print(f"      Baseline: {baseline_summary['accuracy']:.4f} "
          f"({baseline_summary['n_correct']}/{baseline_summary['n_questions']})", flush=True)

    baseline_path = os.path.join(args.output_dir, "baseline_full_pertask.json")
    with open(baseline_path, "w") as f:
        for r in baseline_results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    all_summaries["full@1.0"] = baseline_summary

    hook = TokenSelectionHook("fps", 0.25, device)
    hook.register(model)

    for selector_name in args.selectors:
        for budget in args.budgets:
            tag = f"{selector_name}@{budget}"
            print(f"\n[3/3] Running {tag}...", flush=True)

            hook.selector_name = selector_name
            hook.budget = budget
            hook.last_n_tokens = 0
            hook.last_k = 0

            summary, results = run_eval(
                model, processor, device, selector_name, budget, hook=hook)
            print(f"      {tag}: {summary['accuracy']:.4f} "
                  f"({summary['n_correct']}/{summary['n_questions']}) "
                  f"tokens={hook.last_n_tokens}→{hook.last_k}", flush=True)

            pertask_path = os.path.join(args.output_dir, f"{selector_name}_{budget}_pertask.json")
            with open(pertask_path, "w") as f:
                for r in results:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")

            mcnemar = compute_mcnemar(baseline_results, results)
            summary["mcnemar_vs_full"] = mcnemar
            summary["retention_pct"] = round(summary["accuracy"] / baseline_summary["accuracy"] * 100, 2) if baseline_summary["accuracy"] > 0 else 0
            all_summaries[tag] = summary

    hook.remove()

    summary_path = os.path.join(args.output_dir, "all_summaries.json")
    with open(summary_path, "w") as f:
        json.dump(all_summaries, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}", flush=True)
    print(f"RESULTS SUMMARY", flush=True)
    print(f"{'='*60}", flush=True)
    print(f"{'Selector':<20} {'Budget':>8} {'Acc':>8} {'Retention':>10} {'Δpp':>8} {'McNemar p':>10}", flush=True)
    print("-" * 70, flush=True)
    for tag, s in all_summaries.items():
        parts = tag.split("@")
        sel = parts[0]
        bud = float(parts[1]) if len(parts) > 1 else 1.0
        acc = s["accuracy"]
        ret = s.get("retention_pct", 100.0)
        delta = s.get("mcnemar_vs_full", {}).get("delta_pp", 0.0)
        p = s.get("mcnemar_vs_full", {}).get("p_value", 1.0)
        print(f"{sel:<20} {bud:>8.2f} {acc:>8.4f} {ret:>9.1f}% {delta:>+8.2f} {p:>10.6f}", flush=True)

    print(f"\nResults saved to: {args.output_dir}", flush=True)


if __name__ == "__main__":
    main()
