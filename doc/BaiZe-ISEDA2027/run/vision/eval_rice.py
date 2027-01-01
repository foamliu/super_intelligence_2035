#!/usr/bin/env python3
"""Baize2B MLLM (RiCEViT) Evaluation on 13 benchmarks.

Evaluates on: AI2D, BLINK, ChartQA, CountBench, DocVQA, InfoVQA, MMMU, MMMU-Pro,
              MME, MMStar, OCRBench, RealWorldQA, WaveView
Reports: accuracy per benchmark, saves raw predictions JSON.
Uses RiCEViT as vision encoder (CLIPImageProcessor, 560px, 1601 tokens).
"""
import os
import sys
import json
import time
import argparse
import torch
from datetime import datetime
from PIL import Image
import re

os.environ.setdefault('https_proxy', 'http://172.19.92.25:13128')
os.environ.setdefault('http_proxy', 'http://172.19.92.25:13128')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model import LlavaBaiZe, build_tokenizer, _patch_prepare_inputs_for_generation
from transformers import CLIPImageProcessor, AutoTokenizer

LLM_PATH_DEFAULT = '/nas_data/app.e0031982/models/baize2b/hf_iter_600000'
VISION_PATH = '/nas_data/app.e0031982/models/rice-vit-large-patch14-560'

WAVEVIEW_BENCH = '/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench'
WAVEVIEW_BENCH_JSONL = os.path.join(WAVEVIEW_BENCH, 'bench.jsonl')

_MS_CACHE = '/home/app.e0031982/.cache/modelscope/hub/datasets'
_HF_CACHE = '/home/app.e0031982/.cache/huggingface/datasets'


def _load_arrow_offline(glob_pattern, max_samples=None):
    """Load arrow files from local cache using pyarrow (no network needed).
    Converts image fields (dict with 'bytes') to PIL Images.
    Returns list of dicts, or None if no files found."""
    import pyarrow as pa
    import pyarrow.ipc as ipc
    import glob as _glob
    import io as _io
    files = sorted(_glob.glob(glob_pattern))
    if not files:
        return None
    tables = []
    for f in files:
        try:
            with pa.memory_map(f, 'r') as source:
                reader = ipc.open_stream(source)
                tables.append(reader.read_all())
        except Exception:
            continue
    if not tables:
        return None
    table = pa.concat_tables(tables)
    if max_samples and max_samples < table.num_rows:
        table = table.slice(0, max_samples)
    rows = table.to_pylist()
    for row in rows:
        for key, val in list(row.items()):
            if isinstance(val, dict) and 'bytes' in val and val['bytes'] is not None:
                try:
                    row[key] = Image.open(_io.BytesIO(val['bytes'])).convert('RGB')
                except Exception:
                    row[key] = None
            elif isinstance(val, dict) and 'path' in val and val.get('path') and not val.get('bytes'):
                try:
                    row[key] = Image.open(val['path']).convert('RGB')
                except Exception:
                    row[key] = None
    return rows


def load_model(ckpt_path, device='cuda:0', llm_path=None):
    dtype = torch.bfloat16
    if llm_path is None:
        llm_path = LLM_PATH_DEFAULT

    tokenizer, image_token_id = build_tokenizer(llm_path)
    image_processor = CLIPImageProcessor.from_pretrained(VISION_PATH)

    model = LlavaBaiZe(
        llm_path=llm_path,
        vision_encoder_path=VISION_PATH,
        torch_dtype=dtype,
        vision_encoder_type='rice',
    )
    model.image_token_id = image_token_id

    num_new_tokens = len(tokenizer) - model.llm.config.vocab_size
    if num_new_tokens > 0:
        model.llm.resize_token_embeddings(len(tokenizer))

    proj_path = os.path.join(ckpt_path, 'projector.pt')
    if os.path.exists(proj_path):
        proj_sd = torch.load(proj_path, map_location='cpu')
        model.projector.load_state_dict(proj_sd)
        print(f"Loaded projector from {proj_path}")
    else:
        print(f"WARNING: No projector.pt at {proj_path}, using random init")

    lora_dir = os.path.join(ckpt_path, 'lora_adapter')
    adapter_file = os.path.join(ckpt_path, 'adapter_model.safetensors')
    if os.path.exists(lora_dir):
        from peft import PeftModel
        model.llm = PeftModel.from_pretrained(model.llm, lora_dir)
        print(f"Loaded LoRA adapter from {lora_dir}")
    elif os.path.exists(adapter_file):
        from peft import PeftModel
        model.llm = PeftModel.from_pretrained(model.llm, ckpt_path)
        print(f"Loaded LoRA adapter from {ckpt_path}")
    elif os.path.exists(os.path.join(ckpt_path, 'model.safetensors')):
        from transformers import AutoModelForCausalLM
        model.llm = AutoModelForCausalLM.from_pretrained(ckpt_path, torch_dtype=dtype, trust_remote_code=True)
        if num_new_tokens > 0:
            model.llm.resize_token_embeddings(len(tokenizer))
        _patch_prepare_inputs_for_generation(model.llm)
        print(f"Loaded full LLM from {ckpt_path} (patched prepare_inputs_for_generation)")

    model = model.to(device)
    model.eval()
    return model, tokenizer, image_processor, image_token_id


def extract_mc_answer(response, choices=None):
    response = response.strip()
    if not response:
        return ''
    letters = ['A', 'B', 'C', 'D', 'E', 'F']
    if choices:
        letters = letters[:len(choices)]
    for letter in letters:
        for pattern in [
            rf'^{letter}[\.\)\,\:\s]',
            rf'^{letter}$',
            rf'answer\s*(?:is|:)\s*{letter}',
            rf'(?:choose|select|option)\s*{letter}',
            rf'\b{letter}\b',
        ]:
            if re.search(pattern, response, re.IGNORECASE):
                return letter
    first_char = response[0].upper()
    if first_char in letters:
        return first_char
    return ''


def vqa_match(response, answer):
    response_lower = response.lower().strip()
    answer_lower = str(answer).lower().strip().rstrip('.')
    if not answer_lower:
        return False
    if answer_lower == response_lower.rstrip('.'):
        return True
    if response_lower.startswith(answer_lower):
        return True
    words = response_lower.split()
    if answer_lower in words:
        return True
    for w in words:
        w_clean = w.strip('.,!?;:\'"()[]{}')
        if w_clean == answer_lower:
            return True
    first_word = words[0].strip('.,!?;:\'"()[]{}') if words else ''
    if first_word == answer_lower:
        return True
    return answer_lower in response_lower


def generate_response(model, tokenizer, image_processor, image_token_id,
                      image, question, max_new_tokens=512, device='cuda:0'):
    pixel_values = image_processor(images=image, return_tensors="pt")["pixel_values"].to(device, dtype=torch.bfloat16)
    with torch.no_grad():
        try:
            responses = model.generate(
                tokenizer=tokenizer,
                images=pixel_values,
                prompt_text=question,
                max_new_tokens=max_new_tokens,
                device=device,
            )
            resp = responses[0].strip()
            for sep in ['<｜Assistant｜>', '<|Assistant|>', '<｜end▁of▁sentence｜>']:
                if sep in resp:
                    resp = resp.split(sep)[0].strip()
            return resp
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            return "[OOM]"
        except Exception as e:
            return f"[ERROR: {e}]"


# ---- Per-benchmark loaders ----

def load_mmmu(max_samples, device='cuda:0'):
    from datasets import Dataset as HFDataset
    arrow = '/home/app.e0031982/.cache/modelscope/hub/datasets/lmms-lab___mmmu/default-65fe5ef05a7daac4/0.0.0/master/mmmu-validation.arrow'
    ds = HFDataset.from_file(arrow)
    print(f"  MMMU validation: {len(ds)} samples")
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image_1')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '').replace('<image 1>', '').strip()
        options = item.get('options', [])
        choices = None
        if options and isinstance(options, list):
            choices = [(chr(65 + j), str(o)) for j, o in enumerate(options) if j < 6]
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', '').strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


def load_chartqa(max_samples, device='cuda:0'):
    from datasets import Dataset as HFDataset
    arrow = '/home/app.e0031982/.cache/modelscope/hub/datasets/lmms-lab___chart_qa/default-55911d21b344d536/0.0.0/master/chart_qa-test.arrow'
    ds = HFDataset.from_file(arrow)
    print(f"  ChartQA test: {len(ds)} samples")
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', item.get('query', ''))
        answer = str(item.get('answer', '')).strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': None, 'is_mc': False, 'idx': i})
    return samples


def load_ocrbench(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for split in ['test', 'validation', 'train']:
        try:
            ds = MsDataset.load('lmms-lab/OCRBench', split=split, trust_remote_code=True)
            print(f"  OCRBench {split}: {len(ds)} samples")
            break
        except Exception as e:
            print(f"  OCRBench split={split}: {str(e)[:100]}")
            continue
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/evalscope___ocr_bench/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  OCRBench: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', item.get('query', ''))
        answer = item.get('answer', '')
        if isinstance(answer, list):
            answer = answer[0] if answer else ''
        answer = str(answer).strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': None, 'is_mc': False, 'idx': i})
    return samples


def load_docvqa(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for split in ['validation', 'test', 'train', 'val']:
        try:
            ds = MsDataset.load('lmms-lab/DocVQA', split=split, trust_remote_code=True)
            print(f"  DocVQA {split}: {len(ds)} samples")
            break
        except Exception as e:
            print(f"  DocVQA split={split}: {str(e)[:100]}")
            continue
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/lmms-lab___doc_vqa/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  DocVQA: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        answers = item.get('answers', [])
        if isinstance(answers, list) and answers:
            answer = str(answers[0]).strip()
        else:
            answer = str(item.get('answer', '')).strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': None, 'is_mc': False, 'idx': i,
                        'answers_list': answers if isinstance(answers, list) else [answer]})
    return samples


def load_mme(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for split in ['test', 'validation', 'train']:
        try:
            ds = MsDataset.load('lmms-lab/MME', split=split, trust_remote_code=True)
            print(f"  MME {split}: {len(ds)} samples")
            break
        except Exception as e:
            print(f"  MME split={split}: {str(e)[:100]}")
            continue
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/lmms-lab___mme/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  MME: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        answer = str(item.get('answer', '')).strip().upper()
        if answer in ['YES', 'Y']:
            answer = 'Yes'
        elif answer in ['NO', 'N']:
            answer = 'No'
        question += "\n\nAnswer with 'Yes' or 'No' only."
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': ['Yes', 'No'], 'is_mc': False, 'idx': i,
                        'answers_list': [answer, answer.lower()]})
    return samples


def load_waveview(max_samples, device='cuda:0'):
    if not os.path.exists(WAVEVIEW_BENCH_JSONL):
        print(f"  WaveView bench not found at {WAVEVIEW_BENCH_JSONL}")
        return []
    with open(WAVEVIEW_BENCH_JSONL) as f:
        items = [json.loads(l) for l in f if l.strip()]
    print(f"  WaveView: {len(items)} items")
    samples = []
    for i, item in enumerate(items):
        if max_samples and i >= max_samples:
            break
        img_path = os.path.join(WAVEVIEW_BENCH, item['image'])
        if not os.path.exists(img_path):
            continue
        try:
            image = Image.open(img_path).convert('RGB')
        except:
            continue
        question = item['question']
        samples.append({'image': image, 'question': question, 'answer': '',
                        'choices': None, 'is_mc': False, 'idx': i,
                        'qid': item.get('qid', str(i)),
                        'level': item.get('level', ''),
                        'skill': item.get('skill', '')})
    return samples


def load_ai2d(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for split in ['test', 'validation', 'train', 'dev']:
        try:
            ds = MsDataset.load('lmms-lab/ai2d', split=split, trust_remote_code=True)
            print(f"  AI2D {split}: {len(ds)} samples")
            break
        except Exception as e:
            print(f"  AI2D split={split}: {str(e)[:100]}")
            continue
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/lmms-lab___ai2d/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  AI2D: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        choices_raw = item.get('text') or item.get('choices') or item.get('options')
        choices = None
        if choices_raw:
            if isinstance(choices_raw, str):
                opts = [o.strip() for o in choices_raw.split('\n') if o.strip()]
                if len(opts) > 1:
                    choices = [(chr(65 + j), o) for j, o in enumerate(opts) if j < 6]
            elif isinstance(choices_raw, list):
                choices = [(chr(65 + j), str(o)) for j, o in enumerate(choices_raw) if j < 6]
        if choices:
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', item.get('label', ''))
        if isinstance(answer, int):
            answer = chr(65 + answer)
        elif isinstance(answer, str):
            answer = answer.strip()
            if answer and answer[0].upper() in 'ABCDEF':
                answer = answer[0].upper()
            elif answer.isdigit():
                answer = chr(65 + int(answer))
        samples.append({'image': image, 'question': question, 'answer': str(answer),
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


def load_blink(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for split in ['val', 'validation', 'test', 'train']:
        try:
            ds = MsDataset.load('lmms-lab/BLINK', split=split, trust_remote_code=True)
            print(f"  BLINK {split}: {len(ds)} samples")
            break
        except Exception as e:
            print(f"  BLINK split={split}: {str(e)[:100]}")
            continue
    if ds is None:
        ds = _load_arrow_offline(f'{_HF_CACHE}/blink_val_combined/data-*.arrow')
        if ds is not None:
            print(f"  BLINK: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img') or item.get('image_1')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        choices_raw = item.get('choices') or item.get('options')
        choices = None
        if choices_raw and isinstance(choices_raw, list):
            choices = [(chr(65 + j), str(o)) for j, o in enumerate(choices_raw) if j < 6]
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', '').strip()
        m = re.search(r'[ABCDEF]', answer)
        if m:
            answer = m.group(0).upper()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


def load_countbench(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for repo in ['vikhyatk/countbench_qa', 'lmms-lab/CountBench']:
        for split in ['test', 'validation', 'train', 'val']:
            try:
                ds = MsDataset.load(repo, split=split, trust_remote_code=True)
                print(f"  CountBench {repo} {split}: {len(ds)} samples")
                break
            except Exception as e:
                print(f"  CountBench {repo} split={split}: {str(e)[:100]}")
                continue
        if ds is not None:
            break
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/vikhyatk___count_bench_qa/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  CountBench: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', item.get('query', ''))
        answer = item.get('number', item.get('answer', ''))
        answer = str(answer).strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': None, 'is_mc': False, 'idx': i,
                        'answers_list': [answer]})
    return samples


def load_infovqa(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for repo in ['lmms-lab/InfoVQA', 'lmms-lab/InfographicVQA']:
        for split in ['validation', 'val', 'test', 'train']:
            try:
                ds = MsDataset.load(repo, split=split, trust_remote_code=True)
                print(f"  InfoVQA {repo} {split}: {len(ds)} samples")
                break
            except Exception as e:
                print(f"  InfoVQA {repo} split={split}: {str(e)[:100]}")
                continue
        if ds is not None:
            break
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/hutchinsonian___info_vqa/default-*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  InfoVQA: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', item.get('query', ''))
        answers = item.get('answers', [])
        if isinstance(answers, list) and answers:
            answer = str(answers[0]).strip()
        else:
            answer = str(item.get('answer', '')).strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': None, 'is_mc': False, 'idx': i,
                        'answers_list': answers if isinstance(answers, list) else [answer]})
    return samples


def load_mmmu_pro(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for repo in ['lmms-lab/MMMU-Pro', 'MMMU/MMMU-Pro']:
        for split in ['test', 'validation', 'dev', 'train']:
            try:
                ds = MsDataset.load(repo, split=split, trust_remote_code=True)
                print(f"  MMMU-Pro {repo} {split}: {len(ds)} samples")
                break
            except Exception as e:
                print(f"  MMMU-Pro {repo} split={split}: {str(e)[:100]}")
                continue
        if ds is not None:
            break
    if ds is None:
        return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('image_1') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '').replace('<image 1>', '').strip()
        options = item.get('options', [])
        choices = None
        if options and isinstance(options, list):
            choices = [(chr(65 + j), str(o)) for j, o in enumerate(options) if j < 6]
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', '').strip()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


def load_mmstar(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for repo in ['Lin-Chen/MMStar', 'lmms-lab/MMStar']:
        for split in ['val', 'validation', 'test', 'train']:
            try:
                ds = MsDataset.load(repo, split=split, trust_remote_code=True)
                print(f"  MMStar {repo} {split}: {len(ds)} samples")
                break
            except Exception as e:
                print(f"  MMStar {repo} split={split}: {str(e)[:100]}")
                continue
        if ds is not None:
            break
    if ds is None:
        ds = _load_arrow_offline(f'{_MS_CACHE}/evalscope___mm_star/*/0.0.0/master/*.arrow')
        if ds is not None:
            print(f"  MMStar: loaded {len(ds)} from local arrow cache (offline)")
        else:
            return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        choices_raw = item.get('choices') or item.get('options')
        choices = None
        if choices_raw and isinstance(choices_raw, list):
            choices = [(chr(65 + j), str(o)) for j, o in enumerate(choices_raw) if j < 6]
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', '').strip()
        if answer and answer[0].upper() in 'ABCDEF':
            answer = answer[0].upper()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


def load_realworldqa(max_samples, device='cuda:0'):
    from modelscope.msdatasets import MsDataset
    ds = None
    for repo in ['lmms-lab/RealWorldQA', 'openai/realworldqa']:
        for split in ['test', 'validation', 'train']:
            try:
                ds = MsDataset.load(repo, split=split, trust_remote_code=True)
                print(f"  RealWorldQA {repo} {split}: {len(ds)} samples")
                break
            except Exception as e:
                print(f"  RealWorldQA {repo} split={split}: {str(e)[:100]}")
                continue
        if ds is not None:
            break
    if ds is None:
        return []
    samples = []
    for i, item in enumerate(ds):
        if max_samples and i >= max_samples:
            break
        image = item.get('image') or item.get('img')
        if image is None:
            continue
        if isinstance(image, str):
            try:
                image = Image.open(image).convert('RGB')
            except:
                continue
        question = item.get('question', '')
        choices_raw = item.get('choices') or item.get('options')
        choices = None
        if choices_raw and isinstance(choices_raw, list):
            choices = [(chr(65 + j), str(o)) for j, o in enumerate(choices_raw) if j < 6]
            question += "\n\n" + "\n".join(f"{l}. {v}" for l, v in choices)
            question += "\n\nAnswer with the letter (A/B/C/D) only."
        answer = item.get('answer', '').strip()
        if answer and answer[0].upper() in 'ABCDEF':
            answer = answer[0].upper()
        samples.append({'image': image, 'question': question, 'answer': answer,
                        'choices': [c[0] for c in choices] if choices else None, 'is_mc': True, 'idx': i})
    return samples


BENCHMARK_LOADERS = {
    'ai2d': load_ai2d,
    'blink': load_blink,
    'chartqa': load_chartqa,
    'countbench': load_countbench,
    'docvqa': load_docvqa,
    'infovqa': load_infovqa,
    'mmmu': load_mmmu,
    'mmmu_pro': load_mmmu_pro,
    'mme': load_mme,
    'mmstar': load_mmstar,
    'ocrbench': load_ocrbench,
    'realworldqa': load_realworldqa,
    'waveview': load_waveview,
}


def evaluate_benchmark(model, tokenizer, image_processor, image_token_id,
                       benchmark_name, max_samples=None, device='cuda:0'):
    loader = BENCHMARK_LOADERS.get(benchmark_name)
    if loader is None:
        return {"benchmark": benchmark_name, "accuracy": 0.0, "total": 0, "results": [], "error": f"Unknown benchmark {benchmark_name}"}

    samples = loader(max_samples, device=device)
    if not samples:
        return {"benchmark": benchmark_name, "accuracy": 0.0, "total": 0, "results": [], "error": "No samples loaded"}

    results = []
    correct = 0
    total = 0

    short_answer_benchmarks = {'infovqa', 'docvqa', 'chartqa', 'countbench', 'ocrbench'}

    for s in samples:
        image = s['image']
        question = s['question']
        answer = s['answer']
        is_mc = s['is_mc']
        choices = s.get('choices')

        is_short_answer = benchmark_name.lower() in short_answer_benchmarks
        max_new = 32 if is_short_answer else (64 if is_mc else 128)

        response = generate_response(model, tokenizer, image_processor, image_token_id,
                                     image, question, max_new_tokens=max_new,
                                     device=device)

        if benchmark_name == 'waveview':
            is_correct = None
        elif is_mc:
            predicted = extract_mc_answer(response, choices)
            gt = answer.strip().upper()[0] if answer.strip() else ''
            is_correct = predicted == gt
        else:
            answers_list = s.get('answers_list', [answer])
            is_correct = any(vqa_match(response, a) for a in answers_list) if answers_list else False

        result_entry = {
            "question": str(question)[:200],
            "answer": str(answer)[:200],
            "response": response[:200],
        }
        if benchmark_name == 'waveview':
            result_entry['qid'] = s.get('qid', '')
            result_entry['level'] = s.get('level', '')
            result_entry['skill'] = s.get('skill', '')
        else:
            result_entry['correct'] = is_correct
        results.append(result_entry)

        if is_correct:
            correct += 1
        total += 1

        if total % 10 == 0 and benchmark_name != 'waveview':
            print(f"  [{total}] Acc: {correct/max(total,1):.2%}", flush=True)
        elif total % 10 == 0:
            print(f"  [{total}] Processing...", flush=True)

    if benchmark_name == 'waveview':
        pred_path = None
        accuracy = 0.0
        correct = 0
        try:
            sys.path.insert(0, WAVEVIEW_BENCH)
            import check as check_mod
            pred_path = os.path.join('/tmp', f'waveview_pred_{int(time.time())}.jsonl')
            with open(pred_path, 'w') as f:
                for r in results:
                    f.write(json.dumps({"qid": r.get('qid', ''), "pred": r['response']}, ensure_ascii=False) + "\n")
            scored_path = os.path.join('/tmp', f'waveview_scored_{int(time.time())}.json')
            summary_path = os.path.join('/tmp', f'waveview_summary_{int(time.time())}.json')
            summary = check_mod.score_file(pred_path, out_path=scored_path, summary_path=summary_path)
            accuracy = summary['accuracy']
            correct = summary.get('n_correct', int(accuracy * total))
            print(f"  WaveView scored: {correct}/{summary['n']} = {accuracy:.2%}")
            print(f"  By level: {json.dumps(summary.get('by_level', {}))}")
            for r in results:
                r['correct'] = None
        except Exception as e:
            print(f"  WaveView scoring error: {e}")
    else:
        accuracy = correct / total if total > 0 else 0.0

    return {"benchmark": benchmark_name, "accuracy": accuracy, "total": total, "correct": correct, "results": results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ckpt', type=str, required=True)
    parser.add_argument('--llm_path', type=str, default=None)
    parser.add_argument('--output-dir', type=str, required=True)
    parser.add_argument('--max-samples', type=int, default=100)
    parser.add_argument('--benchmarks', type=str, nargs='+',
                        default=['ai2d', 'blink', 'chartqa', 'countbench', 'docvqa',
                                 'infovqa', 'mmmu', 'mmmu_pro', 'mme', 'mmstar',
                                 'ocrbench', 'realworldqa', 'waveview'])
    parser.add_argument('--device', type=str, default='cuda:0')
    parser.add_argument('--label', type=str, default='', help='Label for this eval run')
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"[{datetime.now()}] Loading model from {args.ckpt}...", flush=True)
    model, tokenizer, image_processor, image_token_id = load_model(args.ckpt, device=args.device, llm_path=args.llm_path)
    print("Model loaded.", flush=True)

    all_results = []
    for bench in args.benchmarks:
        print(f"\n[{datetime.now()}] Evaluating {bench}...", flush=True)
        try:
            result = evaluate_benchmark(model, tokenizer, image_processor, image_token_id,
                                        bench, max_samples=args.max_samples, device=args.device)
            all_results.append(result)
            print(f"  {bench} accuracy: {result['accuracy']:.2%} ({result.get('total',0)} samples)", flush=True)
        except Exception as e:
            print(f"  Error evaluating {bench}: {e}", flush=True)
            all_results.append({"benchmark": bench, "accuracy": 0.0, "total": 0, "results": [], "error": str(e)})

    label = args.label or datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = os.path.join(args.output_dir, f'eval_rice_{label}.json')
    with open(json_path, 'w') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False, default=str)
    print(f"\nRaw JSON saved to {json_path}", flush=True)

    summary_path = os.path.join(args.output_dir, f'summary_rice_{label}.json')
    summary = {}
    for r in all_results:
        summary[r['benchmark']] = {
            'accuracy': r.get('accuracy', 0.0),
            'total': r.get('total', 0),
            'correct': r.get('correct', int(r.get('accuracy', 0.0) * r.get('total', 0))),
        }
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"Summary saved to {summary_path}", flush=True)

    print(f"\n{'='*40}")
    print("Evaluation Summary (RiCEViT):")
    for r in all_results:
        print(f"  {r['benchmark']}: {r.get('accuracy',0):.2%} ({r.get('total',0)} samples)")
    print(f"{'='*40}")


if __name__ == '__main__':
    main()
