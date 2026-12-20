import time, resource, os, sys

# Block CUDA-only kernels (causal_conv1d / mamba_ssm) so transformers falls back to
# the reference PyTorch implementation of the mamba2 mixer (F.conv1d + torch SSM scan).
for _pkg in ("causal_conv1d", "mamba_ssm"):
    sys.modules[_pkg] = None

import torch
from transformers import AutoModelForCausalLM
from peft import LoraConfig, get_peft_model

CKPT = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/hf_iter_530000"
TORCH_THREADS = int(os.environ.get("SMOKE_THREADS", "16"))

torch.set_num_threads(TORCH_THREADS)
torch.set_num_interop_threads(1)

def rss_mb():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    return -1.0

t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(CKPT, dtype=torch.float32, low_cpu_mem_usage=True)
load_sec = time.time() - t0
print(f"LOAD_SEC={load_sec:.2f} rss_after_load={rss_mb():.0f}MB params={sum(p.numel() for p in model.parameters())/1e9:.3f}B")

lora = LoraConfig(
    r=8, lora_alpha=16, lora_dropout=0.0, bias="none", task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "in_proj", "out_proj", "up_proj", "down_proj"],
)
model = get_peft_model(model, lora)
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"TRAINABLE={trainable} ({100*trainable/sum(p.numel() for p in model.parameters()):.4f}%)")

opt = torch.optim.AdamW(model.parameters(), lr=1e-4)
V = model.config.vocab_size
B, L = 1, 128
dummy = torch.randint(0, V, (B, L))
labels = dummy.clone()

model.train()
ru_after_load = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
print(f"rss_after_lora={rss_mb():.0f}MB ru_maxrss_after_load={ru_after_load:.0f}MB")

for step in range(6):
    t = time.time()
    opt.zero_grad(set_to_none=True)
    out = model(input_ids=dummy, labels=labels)
    loss = out.loss
    loss.backward()
    opt.step()
    dt = time.time() - t
    print(f"STEP {step}: loss={loss.item():.4f} dt={dt:.2f}s rss={rss_mb():.0f}MB")

ru_end = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
print(f"DONE ru_maxrss_final={ru_end:.0f}MB")
