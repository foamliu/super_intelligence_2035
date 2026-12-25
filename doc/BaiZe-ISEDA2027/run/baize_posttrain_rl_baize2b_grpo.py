#!/usr/bin/env python3
"""baize_posttrain_rl_baize2b_grpo.py — GRPO RL loop for BaiZe-2B (NemotronH)
to strengthen math + coding abilities. Also implements the DAPO 4 improvements
(arXiv:2503.14476) as opt-in flags for the 2026-12-14 16:3x user directive.

Based on baize_posttrain_rl_grpo_loop.py, adapted for:
  - BaiZe-2B base model (NemotronHForCausalLM, Mamba2-Transformer hybrid)
  - Math + coding verifiable rewards (not EDA proxy rewards)
  - JSONL data format (not parquet)
  - chat template (from tokenizer_config.json / injected chat_template.jinja)

DAPO 4 improvements (all loss/sampling-layer, no architecture change):
  1. Clip-Higher:    --clip-high 0.28  -> asymmetric clamp [1-0.2, 1+0.28]
  2. Dynamic Sampl.: --dynamic-sampling [--oversample-factor 2.0] -> drop
                     groups with acc==0 or acc==1 (no-gradient groups)
  3. Token-level PG: already the default (masked_mean over all tokens)
  4. Overlong ReSh.: --overlong-filter (drop truncated samples) and/or
                     --overlong-punish <x> (soft linear deduction)

Usage:
  python baize_posttrain_rl_baize2b_grpo.py --smoke
  python baize_posttrain_rl_baize2b_grpo.py --total-steps 200
  # full DAPO arm (also pass --kl-coef 0.0 --lr 1e-6 from launch):
  python baize_posttrain_rl_baize2b_grpo.py --dapo --group-size 16 \
      --rl-data rl_math_code_data_gsm8k.jsonl \
      --reward-fn-path baize_posttrain_rl_math_code_rewards_v2.py
"""
from __future__ import annotations

import sys
sys.modules["mamba_ssm"] = None
sys.modules["causal_conv1d"] = None
sys.modules["causal_conv1d_cuda"] = None

import argparse
import importlib.util
import json
import logging
import os
import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch

logger = logging.getLogger("baize2b_grpo")

MODEL_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
CHAT_TEMPLATE = (
    "{% for message in messages %}"
    "{% if message['role'] == 'user' %}{{ message['content'] }}\n"
    "{% endif %}"
    "{% if message['role'] == 'assistant' %}{{ message['content'] }}\n"
    "{% endif %}"
    "{% endfor %}"
)

EPS_ADV = 1e-4


@dataclass
class Cfg:
    model_path: str = MODEL_PATH
    rl_data: str = ""
    reward_fn_path: str = ""
    output_dir: str = ""
    group_size: int = 4
    batch_prompts: int = 2
    total_steps: int = 200
    save_freq: int = 50
    log_freq: int = 1
    lr: float = 3.0e-6
    kl_coef: float = 0.02
    clip_ratio: float = 0.2
    clip_high: float = 0.0
    temperature: float = 0.7
    top_p: float = 0.95
    max_prompt_len: int = 512
    max_response_len: int = 512
    ppo_epochs: int = 1
    grad_checkpointing: bool = True
    seed: int = 42
    smoke: bool = False
    dry_run: bool = False
    max_grad_norm: float = 1.0
    bf16: bool = True
    device: str = "cuda:0"
    dapo: bool = False
    dynamic_sampling: bool = False
    oversample_factor: float = 2.0
    overlong_filter: bool = False
    overlong_punish: float = 0.0
    logits_chunk: int = 4

    def dapo_defaults(self) -> None:
        if self.dapo:
            if self.clip_high <= 0.0:
                self.clip_high = 0.28
            self.dynamic_sampling = True
            self.overlong_filter = True

    def smoke_defaults(self) -> None:
        if self.smoke:
            self.total_steps = 3
            self.save_freq = 3
            self.batch_prompts = 2
            self.group_size = 4
            self.max_prompt_len = 512
            self.max_response_len = 256
            self.ppo_epochs = 1
            self.kl_coef = 0.0


def load_reward_module(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError("reward fn not found: " + path)
    spec = importlib.util.spec_from_file_location("baize_reward_mc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_rl_data(path: str) -> List[Dict[str, Any]]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            prompt = obj.get("prompt")
            rm = obj.get("reward_model", {})
            if isinstance(prompt, list) and prompt:
                out.append({"prompt": prompt, "reward_model": rm or {}})
    return out


def build_prompt_ids(tokenizer, messages: List[Dict[str, str]],
                     max_len: int) -> torch.Tensor:
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True)
    ids = tokenizer.encode(text, add_special_tokens=True)
    if len(ids) > max_len:
        ids = ids[-max_len:]
    return torch.tensor(ids, dtype=torch.long)


@torch.no_grad()
def generate_group(model, tokenizer, prompt_ids: torch.Tensor, g: int,
                   max_resp: int, temperature: float, top_p: float,
                   device: str) -> torch.Tensor:
    pad_id = tokenizer.pad_token_id
    eos_list = tokenizer.eos_token_id
    eos_ids = set(eos_list if isinstance(eos_list, list) else [eos_list])
    p = prompt_ids.to(device)
    batch = p.unsqueeze(0).expand(g, -1).contiguous()
    attn = torch.ones_like(batch)
    model.eval()
    out = model.generate(
        input_ids=batch, attention_mask=attn, max_new_tokens=max_resp,
        do_sample=True, temperature=temperature, top_p=top_p,
        pad_token_id=pad_id, eos_token_id=list(eos_ids) if eos_ids else None)
    return out


def _logprobs_from_logits(model, full_ids: torch.Tensor, attn_mask: torch.Tensor,
                          loss_mask: torch.Tensor, device: str,
                          grad: bool = False, chunk: int = 4) -> torch.Tensor:
    full_ids = full_ids.to(device)
    attn_mask = attn_mask.to(device)
    loss_mask = loss_mask.to(device)
    targets = full_ids[:, 1:]
    m = loss_mask[:, 1:].float()
    ctx = torch.enable_grad() if grad else torch.no_grad()
    outs: List[torch.Tensor] = []
    with ctx:
        for c0 in range(0, full_ids.shape[0], chunk):
            fb = full_ids[c0:c0 + chunk]
            am = attn_mask[c0:c0 + chunk]
            logits = model(fb, attention_mask=am).logits[:, :-1, :]
            logp = torch.log_softmax(logits, dim=-1)
            tg = fb[:, 1:]
            tok_logp = torch.gather(logp, 2, tg.unsqueeze(-1)).squeeze(-1)
            outs.append(tok_logp * m[c0:c0 + chunk])
    return torch.cat(outs, dim=0)


def masked_mean(x: torch.Tensor, mask: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    return (x * mask).sum() / (mask.sum() + eps)


def run_smoke_or_train(cfg: Cfg) -> None:
    from transformers import AutoModelForCausalLM, AutoTokenizer

    os.makedirs(cfg.output_dir, exist_ok=True)
    torch.manual_seed(cfg.seed)
    random.seed(cfg.seed)
    np.random.seed(cfg.seed)

    logger.info("loading tokenizer from %s", cfg.model_path)
    tokenizer = AutoTokenizer.from_pretrained(
        cfg.model_path, trust_remote_code=True)
    if not tokenizer.chat_template:
        tokenizer.chat_template = CHAT_TEMPLATE
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    pad_id = tokenizer.pad_token_id
    eos_list = tokenizer.eos_token_id
    eos_ids = set(eos_list if isinstance(eos_list, list) else [eos_list])
    logger.info("tokenizer loaded: vocab=%d pad=%s eos=%s",
                tokenizer.vocab_size, pad_id, eos_ids)

    dtype = torch.bfloat16 if cfg.bf16 else torch.float32
    logger.info("loading policy model (%s) on %s", dtype, cfg.device)
    policy = AutoModelForCausalLM.from_pretrained(
        cfg.model_path, torch_dtype=dtype, attn_implementation="sdpa",
        trust_remote_code=True).to(cfg.device)
    if cfg.grad_checkpointing:
        policy.gradient_checkpointing_enable()
        policy.config.use_cache = False
    logger.info("policy loaded: params=%.1fB",
                sum(p.numel() for p in policy.parameters()) / 1e9)

    logger.info("loading frozen reference model")
    ref = AutoModelForCausalLM.from_pretrained(
        cfg.model_path, torch_dtype=dtype, attn_implementation="sdpa",
        trust_remote_code=True).to(cfg.device)
    ref.eval()
    for pp in ref.parameters():
        pp.requires_grad_(False)

    policy.train()
    optim = torch.optim.AdamW(policy.parameters(), lr=cfg.lr,
                              betas=(0.9, 0.95), eps=1e-8, weight_decay=0.0)

    rmod = load_reward_module(cfg.reward_fn_path)
    compute_score = rmod.compute_score
    rows = load_rl_data(cfg.rl_data)
    logger.info("loaded %d RL prompts (%d math + %d code)",
                len(rows),
                sum(1 for r in rows if r["reward_model"].get("task_type") == "math"),
                sum(1 for r in rows if r["reward_model"].get("task_type") == "code"))

    metrics_log: List[Dict[str, Any]] = []
    global_step = 0

    def sample_prompts(n: int) -> List[Dict[str, Any]]:
        return random.sample(rows, min(n, len(rows)))

    for step in range(1, cfg.total_steps + 1):
        t0 = time.time()
        if cfg.dynamic_sampling:
            n_sample = max(cfg.batch_prompts,
                           int(cfg.batch_prompts * cfg.oversample_factor))
            prompts = sample_prompts(n_sample)
        else:
            prompts = sample_prompts(cfg.batch_prompts)
        prompt_ids_list = [build_prompt_ids(tokenizer, pr["prompt"],
                                            cfg.max_prompt_len) for pr in prompts]
        prompt_lens = [p.numel() for p in prompt_ids_list]

        all_full: List[torch.Tensor] = []
        all_rewards: List[float] = []
        group_ids: List[int] = []
        group_task_types: List[str] = []
        all_overlong: List[bool] = []
        for pi, (pr, pids) in enumerate(zip(prompts, prompt_ids_list)):
            full = generate_group(policy, tokenizer, pids, cfg.group_size,
                                  cfg.max_response_len, cfg.temperature,
                                  cfg.top_p, cfg.device)
            rm = pr.get("reward_model", {})
            task_type = rm.get("task_type", "math")
            for gi in range(full.shape[0]):
                resp = full[gi, pids.numel():]
                t_ids = resp.tolist()
                stop = len(t_ids)
                found_stop = False
                for k, tk in enumerate(t_ids):
                    if tk == pad_id or tk in eos_ids:
                        stop = k + 1
                        found_stop = True
                        break
                overlong = not found_stop
                text = tokenizer.decode(t_ids[:stop], skip_special_tokens=True)
                score = compute_score(
                    "math_code", text, rm.get("answer", ""), rm,
                    arm="math_code", step=global_step)
                if cfg.overlong_punish > 0.0 and overlong:
                    score = max(0.0, float(score) - cfg.overlong_punish)
                all_full.append(full[gi].clone())
                all_rewards.append(float(score))
                group_ids.append(pi)
                group_task_types.append(task_type)
                all_overlong.append(overlong)

        keep = [True] * len(all_full)
        if cfg.dynamic_sampling:
            for g in range(len(prompts)):
                idx = [i for i, gid in enumerate(group_ids) if gid == g]
                if not idx:
                    continue
                acc = sum(all_rewards[i] for i in idx) / len(idx)
                if acc <= 0.0 or acc >= 1.0:
                    for i in idx:
                        keep[i] = False
        if cfg.overlong_filter:
            for i in range(len(all_full)):
                if all_overlong[i]:
                    keep[i] = False

        if not any(keep):
            logger.info("step %d/%d: all groups degenerate after DAPO filter, "
                        "skip update", step, cfg.total_steps)
            continue

        all_full = [x for x, k in zip(all_full, keep) if k]
        all_rewards = [x for x, k in zip(all_rewards, keep) if k]
        group_ids = [x for x, k in zip(group_ids, keep) if k]
        group_task_types = [x for x, k in zip(group_task_types, keep) if k]
        all_overlong = [x for x, k in zip(all_overlong, keep) if k]

        Gtot = len(all_full)
        L = max(t.numel() for t in all_full)
        full_batch = torch.full((Gtot, L), pad_id, dtype=torch.long)
        loss_mask = torch.zeros((Gtot, L), dtype=torch.long)
        attn_mask = torch.zeros((Gtot, L), dtype=torch.long)
        for i in range(Gtot):
            g = group_ids[i]
            plen = prompt_lens[g]
            seq = all_full[i]
            slen = seq.numel()
            full_batch[i, :slen] = seq
            resp = seq[plen:]
            stop = resp.numel()
            for j in range(resp.numel()):
                if resp[j].item() == pad_id or resp[j].item() in eos_ids:
                    stop = j + 1
                    break
            real_len = plen + stop
            attn_mask[i, :real_len] = 1
            loss_mask[i, plen:real_len] = 1

        torch.cuda.empty_cache()

        with torch.no_grad():
            old_logp = _logprobs_from_logits(policy, full_batch, attn_mask,
                                             loss_mask, cfg.device, grad=False,
                                             chunk=cfg.logits_chunk)
            ref_logp = _logprobs_from_logits(ref, full_batch, attn_mask,
                                             loss_mask, cfg.device, grad=False,
                                             chunk=cfg.logits_chunk)

        rewards = torch.tensor(all_rewards, dtype=torch.float32, device=cfg.device)
        adv = torch.zeros_like(rewards)
        for g in range(len(prompts)):
            idx = [i for i, gid in enumerate(group_ids) if gid == g]
            if not idx:
                continue
            r = rewards[idx]
            adv[idx] = (r - r.mean()) / (r.std(unbiased=False) + EPS_ADV)

        full_batch_dev = full_batch.to(cfg.device)
        attn_mask_dev = attn_mask.to(cfg.device)
        loss_mask_dev = loss_mask.to(cfg.device)
        upd_info: Dict[str, Any] = {}
        policy.train()
        for epoch in range(cfg.ppo_epochs):
            m = loss_mask_dev[:, 1:].float()
            new_logp_chunks: List[torch.Tensor] = []
            for c0 in range(0, full_batch_dev.shape[0], cfg.logits_chunk):
                fb = full_batch_dev[c0:c0 + cfg.logits_chunk]
                am = attn_mask_dev[c0:c0 + cfg.logits_chunk]
                logits = policy(fb, attention_mask=am).logits[:, :-1, :]
                logp = torch.log_softmax(logits, dim=-1)
                tg = fb[:, 1:]
                new_tok = torch.gather(logp, 2, tg.unsqueeze(-1)).squeeze(-1)
                new_logp_chunks.append(new_tok * m[c0:c0 + cfg.logits_chunk])
            new_logp = torch.cat(new_logp_chunks, dim=0)
            ratio = torch.exp(new_logp - old_logp)
            adv_b = adv.unsqueeze(1).expand_as(new_logp)
            clip_hi = cfg.clip_high if cfg.clip_high > 0.0 else cfg.clip_ratio
            surr1 = ratio * adv_b
            surr2 = torch.clamp(ratio, 1.0 - cfg.clip_ratio,
                                1.0 + clip_hi) * adv_b
            policy_loss = -masked_mean(torch.min(surr1, surr2), m)
            kl_loss = masked_mean(new_logp - ref_logp, m)
            loss = policy_loss + cfg.kl_coef * kl_loss
            optim.zero_grad(set_to_none=True)
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(policy.parameters(),
                                                cfg.max_grad_norm)
            optim.step()
            upd_info = {
                "policy_loss": float(policy_loss.detach().item()),
                "kl_loss": float(kl_loss.detach().item()),
                "grad_norm": float(gn.item()),
                "mean_ratio": float(masked_mean(ratio.detach(), m).item()),
            }

        torch.cuda.empty_cache()

        global_step += 1
        rarr = rewards.detach().cpu().numpy()
        dt = time.time() - t0

        n_math = sum(1 for t in group_task_types if t == "math")
        n_code = sum(1 for t in group_task_types if t == "code")
        math_rewards = [all_rewards[i] for i, t in enumerate(group_task_types) if t == "math"]
        code_rewards = [all_rewards[i] for i, t in enumerate(group_task_types) if t == "code"]

        upd_info.update({
            "step": global_step, "rewards_mean": float(rarr.mean()),
            "rewards_std": float(rarr.std()), "rewards_min": float(rarr.min()),
            "rewards_max": float(rarr.max()),
            "frac_nonzero_reward": float((rarr > 0).mean()),
            "frac_positive_adv": float((adv.detach().cpu().numpy() > 0).mean()),
            "math_mean": float(np.mean(math_rewards)) if math_rewards else 0.0,
            "code_mean": float(np.mean(code_rewards)) if code_rewards else 0.0,
            "n_math": n_math, "n_code": n_code,
            "wall_sec": round(dt, 1),
        })
        if step % cfg.log_freq == 0:
            logger.info("step %d/%d reward=%.4f+-%.4f nz=%.2f posadv=%.2f "
                        "math=%.3f code=%.3f ploss=%.4f kl=%.5f ratio=%.3f gn=%.2f %.1fs",
                        global_step, cfg.total_steps, upd_info["rewards_mean"],
                        upd_info["rewards_std"], upd_info["frac_nonzero_reward"],
                        upd_info["frac_positive_adv"], upd_info["math_mean"],
                        upd_info["code_mean"], upd_info["policy_loss"],
                        upd_info["kl_loss"], upd_info["mean_ratio"],
                        upd_info["grad_norm"], dt)
        metrics_log.append(upd_info)

        if global_step % cfg.save_freq == 0 or global_step == cfg.total_steps:
            ck_dir = os.path.join(cfg.output_dir, "global_step_%d" % global_step)
            os.makedirs(ck_dir, exist_ok=True)
            policy.save_pretrained(ck_dir, safe_serialization=True)
            tokenizer.save_pretrained(ck_dir)
            with open(os.path.join(ck_dir, "optimizer.pt"), "wb") as f:
                torch.save(optim.state_dict(), f)
            try:
                cr = rmod.get_cheat_rate_report()
                with open(os.path.join(cfg.output_dir, "cheat_rate.json"),
                          "w") as f:
                    json.dump(cr, f, indent=2)
                logger.info("cheat_rate: total=%s cheat=%s rate=%s",
                            cr.get("total_rollouts"), cr.get("cheat_detected"),
                            cr.get("cheat_rate"))
            except Exception as e:
                logger.warning("cheat report failed: %s", e)
            logger.info("checkpoint saved -> %s", ck_dir)

    with open(os.path.join(cfg.output_dir, "metrics.jsonl"), "w") as f:
        for mm in metrics_log:
            f.write(json.dumps(mm) + "\n")
    logger.info("DONE. BaiZe-2B RL math+code training complete. "
                "metrics -> %s/metrics.jsonl", cfg.output_dir)


def parse_args() -> Cfg:
    ap = argparse.ArgumentParser(description="BaiZe-2B GRPO RL for math+code")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--model-path", default=MODEL_PATH)
    ap.add_argument("--rl-data", default=os.path.join(here, "rl_math_code_data.jsonl"))
    ap.add_argument("--reward-fn-path",
                    default=os.path.join(here, "baize_posttrain_rl_math_code_rewards.py"))
    ap.add_argument("--output-dir", default=os.path.join(
        here, "rl_baize2b_runs", "baize2b_grpo_math_code_v1"))
    ap.add_argument("--group-size", type=int, default=4)
    ap.add_argument("--batch-prompts", type=int, default=2)
    ap.add_argument("--total-steps", type=int, default=200)
    ap.add_argument("--save-freq", type=int, default=50)
    ap.add_argument("--log-freq", type=int, default=1)
    ap.add_argument("--lr", type=float, default=3.0e-6)
    ap.add_argument("--kl-coef", type=float, default=0.02)
    ap.add_argument("--clip-ratio", type=float, default=0.2)
    ap.add_argument("--clip-high", type=float, default=0.0,
                    help="DAPO Clip-Higher upper bound (1+clip_high); 0 = symmetric")
    ap.add_argument("--dapo", action="store_true",
                    help="enable DAPO 4 improvements (clip-high 0.28 + dynamic sampling + overlong filter)")
    ap.add_argument("--dynamic-sampling", action="store_true",
                    help="DAPO #2: drop groups with acc==0 or acc==1")
    ap.add_argument("--oversample-factor", type=float, default=2.0,
                    help="DAPO #2: oversample prompts by this factor")
    ap.add_argument("--overlong-filter", action="store_true",
                    help="DAPO #4: drop truncated (overlong) samples from loss")
    ap.add_argument("--overlong-punish", type=float, default=0.0,
                    help="DAPO #4: soft linear punishment per overlong sample")
    ap.add_argument("--logits-chunk", type=int, default=4,
                    help="chunk size for full-vocab logits forward (memory)")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--max-prompt-len", type=int, default=512)
    ap.add_argument("--max-response-len", type=int, default=512)
    ap.add_argument("--ppo-epochs", type=int, default=1)
    ap.add_argument("--no-grad-checkpointing", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--device", default="cuda:0")
    args = ap.parse_args()
    cfg = Cfg(
        model_path=args.model_path, rl_data=args.rl_data,
        reward_fn_path=args.reward_fn_path, output_dir=args.output_dir,
        group_size=args.group_size, batch_prompts=args.batch_prompts,
        total_steps=args.total_steps, save_freq=args.save_freq,
        log_freq=args.log_freq, lr=args.lr, kl_coef=args.kl_coef,
        clip_ratio=args.clip_ratio, temperature=args.temperature,
        top_p=args.top_p, max_prompt_len=args.max_prompt_len,
        max_response_len=args.max_response_len, ppo_epochs=args.ppo_epochs,
        grad_checkpointing=not args.no_grad_checkpointing, seed=args.seed,
        smoke=args.smoke, dry_run=args.dry_run, device=args.device)
    cfg.clip_high = args.clip_high
    cfg.dapo = args.dapo
    cfg.dynamic_sampling = args.dynamic_sampling
    cfg.oversample_factor = args.oversample_factor
    cfg.overlong_filter = args.overlong_filter
    cfg.overlong_punish = args.overlong_punish
    cfg.logits_chunk = args.logits_chunk
    cfg.dapo_defaults()
    cfg.smoke_defaults()
    return cfg


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S")
    cfg = parse_args()

    if cfg.dry_run:
        logger.info("DRY-RUN recipe:")
        for k, v in cfg.__dict__.items():
            logger.info("  %s = %s", k, v)
        rows = load_rl_data(cfg.rl_data)
        logger.info("  RL prompts loaded = %d", len(rows))
        logger.info("  reward module = %s", load_reward_module(cfg.reward_fn_path))
        logger.info("DRY-RUN OK (no model loaded, no GPU)")
        return

    run_smoke_or_train(cfg)


if __name__ == "__main__":
    main()
