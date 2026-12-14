#!/usr/bin/env python3
"""Install DeepSeek-V4.1-Flash chat template into BaiZe HF checkpoints.

Blueprint: official DeepSeek-V4.1-Flash chat_template.jinja
  Source: https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/resolve/main/chat_template.jinja
  (ported from encoding/encoding.py in the model repo)

Adaptations for BaiZe (text-only, no multimodal):
  1. Remove IMG (<|deepseek_image|>) variable and all image-block branches
  2. Remove latest_reminder role (not needed for basic text chat)
  3. All role markers already use full-width | (U+FF5C) and _ (U+2581) —
     identical to BaiZe's tokenizer, no character substitution needed.

Token id misalignment fix:
  added_tokens_decoder says: 0=BOS, 1=EOS, 2=PAD
  config.json had:            bos=1, eos=2, pad=0  (WRONG — shifted)
  Fix to:                     bos=0, eos=1, pad=2
  Also fix special_tokens_map.json (eos was empty, pad was wrong)
  Also fix generation_config.json
"""
import json
import os
import sys
import shutil
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent
# run/ is at .../doc/BaiZe-ISEDA2027/run/pretrain/
# BaiZe repo root (with nemo_experiments, convert_mcore_to_hf.py) is separate:
BAIZE_REPO = Path("/nas_train/app.e0031982/code/BaiZe-ISEDA2027")
NEMO_DIR = BAIZE_REPO / "nemo_experiments" / "baize2b"
SRC_TOK_DIR = BAIZE_REPO / "mamba2_hybrid_2b" / "tokenizer_eod"
CONV_SCRIPT = BAIZE_REPO / "convert_mcore_to_hf.py"

# ── Official DeepSeek-V4.1-Flash chat_template.jinja (verbatim) ──
OFFICIAL_TEMPLATE = r'''{#- DeepSeek-V4.1 chat template, ported from encoding/encoding.py in the model repo.
    Extra kwargs: thinking_mode ("thinking" | "chat", default "thinking"; enable_thinking=true/false is accepted
    as an alias), drop_thinking (default true), reasoning_effort (int in [1, 100] or "low"/"medium"/"high"/"max",
    default "high"). Assistant reasoning is read from reasoning_content, or from thinking as an alias. -#}
{%- set IMG = "<｜deepseek_image｜>" -%}
{%- set DSML = "｜DSML｜" -%}

{%- if thinking_mode is not defined -%}
    {%- set thinking_mode = "chat" if (enable_thinking is defined and enable_thinking is not none and not enable_thinking) else "thinking" -%}
{%- endif -%}
{%- if thinking_mode not in ["chat", "thinking"] -%}
    {{- raise_exception("Invalid thinking_mode `" ~ thinking_mode ~ "`, should be \"chat\" or \"thinking\"") -}}
{%- endif -%}
{%- if drop_thinking is not defined -%}{%- set drop_thinking = true -%}{%- endif -%}
{%- if add_generation_prompt is not defined -%}{%- set add_generation_prompt = false -%}{%- endif -%}
{%- if tools is not defined -%}{%- set tools = none -%}{%- endif -%}

{%- if reasoning_effort is not defined or reasoning_effort is none -%}{%- set reasoning_effort = "high" -%}{%- endif -%}
{%- set effort_map = {"low": 50, "medium": 62, "high": 75, "max": 100} -%}
{%- if reasoning_effort is string and reasoning_effort in effort_map -%}
    {%- set budget = effort_map[reasoning_effort] -%}
{%- elif reasoning_effort is integer and 1 <= reasoning_effort <= 100 -%}
    {%- set budget = reasoning_effort -%}
{%- else -%}
    {{- raise_exception("Invalid reasoning effort: " ~ reasoning_effort ~ ", should be int within [1,100] or one of \"low\", \"medium\", \"high\", \"max\"") -}}
{%- endif -%}

{#- Text of text/image blocks joined by blank lines; other block types are dropped. -#}
{%- macro joined_text(blocks) -%}
    {%- set jt = namespace(parts=[]) -%}
    {%- for b in blocks -%}
        {%- if b.type == "text" -%}
            {%- if IMG in (b.text or "") -%}{{- raise_exception("Text block contains image placeholder " ~ IMG ~ ". Images should be separate content blocks.") -}}{%- endif -%}
            {%- set jt.parts = jt.parts + [b.text or ""] -%}
        {%- elif b.type in ["image", "image_url"] -%}
            {%- set jt.parts = jt.parts + [IMG] -%}
        {%- endif -%}
    {%- endfor -%}
    {{- jt.parts | join("\n\n") -}}
{%- endmacro -%}

{#- Splits/validates "ns::name" against an explicit namespace and returns the qualified name. -#}
{%- macro qualified_name(name, ns) -%}
    {%- if ns is mapping -%}{%- set ns = ns.name -%}{%- endif -%}
    {%- set parts = name.split("::", 1) -%}
    {%- if parts | length == 2 -%}
        {%- if ns is not none and ns != parts[0] -%}{{- raise_exception("Conflicting tool namespaces: " ~ ns ~ " != " ~ parts[0]) -}}{%- endif -%}
        {%- set ns = parts[0] -%}
        {%- set name = parts[1] -%}
    {%- endif -%}
    {%- if "::" in name -%}{{- raise_exception("Tool name must not contain '::': " ~ name) -}}{%- endif -%}
    {%- if ns is not none and "::" in ns -%}{{- raise_exception("Tool namespace must not contain '::': " ~ ns) -}}{%- endif -%}
    {{- name if ns is none else ns ~ "::" ~ name -}}
{%- endmacro -%}

{%- macro render_tools(tool_list) -%}
    {%- set ts = namespace(schemas=[]) -%}
    {%- for tool in tool_list -%}
        {%- set fn = tool.function if tool.function is defined else tool -%}
        {%- set ns = tool.namespace if tool.namespace is defined and tool.namespace is not none else fn.get("namespace") -%}
        {%- set schema = namespace(d={}) -%}
        {%- for k, v in fn.items() if k != "namespace" -%}{%- set schema.d = dict(schema.d, **{k: v}) -%}{%- endfor -%}
        {%- set schema.d = dict(schema.d, name=qualified_name(fn.name, ns)) -%}
        {%- if ns is mapping and ns.description -%}
            {%- set schema.d = dict(schema.d, description=ns.description ~ "\n" ~ (fn.description or "")) -%}
        {%- endif -%}
        {%- set ts.schemas = ts.schemas + [schema.d | tojson] -%}
    {%- endfor -%}
    {{- "## Tools\n\nYou have access to a set of tools to help answer the user's question. You can invoke tools by writing a \"<｜DSML｜ calls>\" block like the following:\n\n<｜DSML｜ calls>\n<｜DSML｜ invoke name=\"$TOOL_NAME\">\n<｜DSML｜ parameter name=\"$PARAMETER_NAME\" string=\"true|false\">$PARAMETER_VALUE</｜DSML｜ parameter>\n...\n</｜DSML｜ invoke>\n<｜DSML｜ invoke name=\"$TOOL_NAME2\">\n...\n</｜DSML｜ invoke>\n</｜DSML｜ calls>\n\nString parameters should be specified as is and set `string=\"true\"`. For all other types (numbers, booleans, arrays, objects), pass the value in JSON format and set `string=\"false\"`.\n\nIf thinking_mode is enabled (triggered by <think>), you MUST output your complete reasoning inside <think>...</think> BEFORE any tool calls or final response.\n\nOtherwise, output directly after </think> with tool calls or final response.\n\n### Available Tool Schemas\n\n" -}}
    {{- ts.schemas | join("\n") -}}
    {{- "\n\nYou MUST strictly follow the above defined tool name and parameter schemas to invoke tool calls.\n" -}}
{%- endmacro -%}

{#- 1. Merge tool results (and consecutive user turns) into user messages made of content blocks. -#}
{%- set mns = namespace(list=[]) -%}
{%- for msg in messages -%}
    {%- set content = msg.get("content") -%}
    {%- set is_blocks = content is iterable and content is not string and content is not mapping -%}
    {%- if content is string and IMG in content -%}
        {{- raise_exception("Message content contains image special token " ~ IMG ~ ". Images should be provided as image content blocks.") -}}
    {%- endif -%}
    {%- set rc = msg.reasoning_content if msg.get("reasoning_content") is not none else msg.get("thinking") -%}
    {%- if rc is string and IMG in rc -%}
        {{- raise_exception("reasoning_content contains image special token " ~ IMG) -}}
    {%- endif -%}
    {%- set prev = mns.list[-1] if mns.list else none -%}
    {%- if msg.role == "tool" -%}
        {%- set tblock = {"type": "tool_result", "tool_use_id": msg.get("tool_call_id", ""), "content": joined_text(content) if is_blocks else msg.get("content", "")} -%}
        {%- if prev is not none and prev.role == "user" -%}
            {%- set mns.list = mns.list[:-1] + [dict(prev, content_blocks=prev.content_blocks + [tblock])] -%}
        {%- else -%}
            {%- set mns.list = mns.list + [{"role": "user", "content_blocks": [tblock]}] -%}
        {%- endif -%}
    {%- elif msg.role == "user" -%}
        {%- set blocks = content if is_blocks else [{"type": "text", "text": content or ""}] -%}
        {%- if prev is not none and prev.role == "user" and prev.get("task") is none -%}
            {%- set mns.list = mns.list[:-1] + [dict(prev, content_blocks=prev.content_blocks + blocks)] -%}
        {%- else -%}
            {%- set mns.list = mns.list + [dict(msg, content_blocks=blocks)] -%}
        {%- endif -%}
    {%- else -%}
        {%- set mns.list = mns.list + [msg] -%}
    {%- endif -%}
{%- endfor -%}

{#- Top-level tools attach to a leading system message, or to a new empty one. -#}
{%- if tools -%}
    {%- if mns.list and mns.list[0].role == "system" -%}
        {%- if not mns.list[0].get("tools") -%}{%- set mns.list = [dict(mns.list[0], tools=tools)] + mns.list[1:] -%}{%- endif -%}
    {%- else -%}
        {%- set mns.list = [{"role": "system", "content": "", "tools": tools}] + mns.list -%}
    {%- endif -%}
{%- endif -%}

{#- 2. Reorder tool results to match the tool_calls order of the preceding assistant message. -#}
{%- set sns = namespace(list=[], ids=[]) -%}
{%- for m in mns.list -%}
    {%- if m.role == "assistant" and m.get("tool_calls") -%}
        {%- set sns.ids = [] -%}
        {%- for tc in m.tool_calls -%}
            {%- set sns.ids = sns.ids + [tc.get("id") or tc.get("function", {}).get("id", "")] -%}
        {%- endfor -%}
        {%- set sns.list = sns.list + [m] -%}
    {%- elif m.role == "user" and m.content_blocks -%}
        {%- set tb = namespace(blocks=[]) -%}
        {%- for b in m.content_blocks if b.type == "tool_result" -%}
            {%- set order = namespace(idx=0) -%}
            {%- for tc_id in sns.ids -%}
                {%- if tc_id and tc_id == b.get("tool_use_id", "") -%}{%- set order.idx = loop.index0 -%}{%- endif -%}
            {%- endfor -%}
            {%- set tb.blocks = tb.blocks + [dict(b, _order=order.idx)] -%}
        {%- endfor -%}
        {%- if tb.blocks | length > 1 -%}
            {%- set sorted_blocks = tb.blocks | sort(attribute="_order") -%}
            {%- set rb = namespace(blocks=[], i=0) -%}
            {%- for b in m.content_blocks -%}
                {%- if b.type == "tool_result" -%}
                    {%- set rb.blocks = rb.blocks + [sorted_blocks[rb.i]] -%}
                    {%- set rb.i = rb.i + 1 -%}
                {%- else -%}
                    {%- set rb.blocks = rb.blocks + [b] -%}
                {%- endif -%}
            {%- endfor -%}
            {%- set sns.list = sns.list + [dict(m, content_blocks=rb.blocks)] -%}
        {%- else -%}
            {%- set sns.list = sns.list + [m] -%}
        {%- endif -%}
    {%- else -%}
        {%- set sns.list = sns.list + [m] -%}
    {%- endif -%}
{%- endfor -%}
{%- set msgs = sns.list -%}

{#- Mid-conversation system messages count as user turns. Tools anywhere disable drop_thinking. -#}
{%- set state = namespace(last_user=-1, has_tools=false) -%}
{%- for m in msgs -%}
    {%- if m.role == "user" or (m.role == "system" and loop.index0 > 0) -%}{%- set state.last_user = loop.index0 -%}{%- endif -%}
    {%- if m.get("tools") -%}{%- set state.has_tools = true -%}{%- endif -%}
{%- endfor -%}
{%- set effective_drop = drop_thinking and not state.has_tools -%}
{%- set thinking = thinking_mode == "thinking" -%}

{{- "<｜begin▁of▁sentence｜>" -}}
{#- 3. Render each message. -#}
{%- for m in msgs -%}
    {%- set idx = loop.index0 -%}
    {%- set content = m.get("content") -%}
    {%- if content is iterable and content is not string and content is not mapping -%}{%- set content = joined_text(content) -%}{%- endif -%}

    {%- if idx == 0 -%}
        {%- if thinking or m.role == "system" -%}{{- "<｜System｜>" -}}{%- endif -%}
        {%- if thinking -%}{{- "Reasoning Effort: " ~ budget ~ " (range 1-100, the higher the value, the more thorough the reasoning)\n\n" -}}{%- endif -%}
    {%- endif -%}

    {%- if m.role == "system" -%}
        {%- if idx > 0 -%}{{- "<｜System｜>" -}}{%- endif -%}
        {{- content or "" -}}
        {%- if m.get("tools") -%}{{- "\n\n" ~ render_tools(m.tools) -}}{%- endif -%}
        {%- if m.get("response_format") -%}
            {{- "\n\n## Response Format:\n\nYou MUST strictly adhere to the following schema to reply:\n" ~ (m.response_format | tojson) -}}
        {%- endif -%}

    {%- elif m.role == "user" -%}
        {{- "<｜User｜>" -}}
        {%- set up = namespace(parts=[]) -%}
        {%- for b in m.content_blocks -%}
            {%- if b.type == "text" -%}
                {%- if IMG in (b.text or "") -%}{{- raise_exception("Text block contains image placeholder " ~ IMG ~ ". Images should be separate content blocks.") -}}{%- endif -%}
                {%- set up.parts = up.parts + [b.text or ""] -%}
            {%- elif b.type in ["image", "image_url"] -%}
                {%- set up.parts = up.parts + [IMG] -%}
            {%- elif b.type == "tool_result" -%}
                {%- set tc = b.get("content", "") -%}
                {%- if tc is iterable and tc is not string and tc is not mapping -%}
                    {%- set sub = namespace(parts=[]) -%}
                    {%- for s in tc -%}
                        {%- if s.type == "text" -%}{%- set sub.parts = sub.parts + [s.get("text", "")] -%}
                        {%- elif s.type in ["image", "image_url"] -%}{%- set sub.parts = sub.parts + [IMG] -%}
                        {%- else -%}{%- set sub.parts = sub.parts + ["[Unsupported " ~ s.type ~ "]"] -%}
                        {%- endif -%}
                    {%- endfor -%}
                    {%- set tc = sub.parts | join("\n\n") -%}
                {%- endif -%}
                {%- set up.parts = up.parts + ["<tool_result>" ~ tc ~ "</tool_result>"] -%}
            {%- else -%}
                {%- set up.parts = up.parts + ["[Unsupported " ~ b.type ~ "]"] -%}
            {%- endif -%}
        {%- endfor -%}
        {{- up.parts | join("\n\n") -}}

    {%- elif m.role == "assistant" -%}
        {%- set prev_has_task = idx > 0 and msgs[idx - 1].get("task") is not none -%}
        {%- if thinking and not prev_has_task and (not effective_drop or idx > state.last_user) -%}
            {{- ((m.reasoning_content if m.get("reasoning_content") is not none else m.get("thinking")) or "") ~ "<think>" -}}
        {%- endif -%}
        {{- content or "" -}}
        {%- if m.get("tool_calls") -%}
            {%- set tcs = namespace(lines=[]) -%}
            {%- for tc in m.tool_calls -%}
                {%- set fn = tc.function -%}
                {%- set params = namespace(lines=[]) -%}
                {%- set args = fn.arguments if fn.arguments is mapping else {"arguments": fn.arguments} -%}
                {%- for k, v in args.items() -%}
                    {%- set params.lines = params.lines + ["<" ~ DSML ~ " parameter name=\"" ~ k ~ "\" string=\"" ~ ("true" if v is string else "false") ~ "\">" ~ (v if v is string else v | tojson) ~ "</" ~ DSML ~ " parameter>"] -%}
                {%- endfor -%}
                {%- set name = qualified_name(fn.name, tc.get("namespace") or fn.get("namespace")) -%}
                {%- set tcs.lines = tcs.lines + ["<" ~ DSML ~ " invoke name=\"" ~ name ~ "\">\n" ~ params.lines | join("\n") ~ "\n</" ~ DSML ~ " invoke>"] -%}
            {%- endfor -%}
            {{- "\n\n<" ~ DSML ~ " calls>\n" ~ tcs.lines | join("\n") ~ "\n</" ~ DSML ~ " calls>" -}}
        {%- endif -%}
        {%- if not m.get("wo_eos", false) -%}{{- "<｜end▁of▁sentence｜>" -}}{%- endif -%}

    {%- else -%}
        {{- raise_exception("Unknown role: " ~ m.role) -}}
    {%- endif -%}

    {#- Transition tokens, only when the next message is an assistant turn or this is the last one. -#}
    {%- if loop.last or msgs[idx + 1].role == "assistant" -%}
        {%- set task = m.get("task") -%}
        {%- if task is not none -%}
            {%- set task_tokens = {"action": "<｜action｜>", "query": "<｜query｜>", "authority": "<｜authority｜>", "domain": "<｜domain｜>", "title": "<｜title｜>", "read_url": "<｜read_url｜>"} -%}
            {%- if task not in task_tokens -%}{{- raise_exception("Invalid task: '" ~ task ~ "'") -}}{%- endif -%}
            {%- if task == "action" -%}{{- "<｜Assistant｜>" ~ ("<think>" if thinking else "</think>") -}}{%- endif -%}
            {{- task_tokens[task] -}}
        {%- elif (m.role == "user" or (m.role == "system" and idx > 0)) and (add_generation_prompt or not loop.last) -%}
            {{- "<｜Assistant｜>" ~ ("<think>" if thinking and (not effective_drop or idx >= state.last_user) else "</think>") -}}
        {%- endif -%}
    {%- endif -%}
{%- endfor -%}
'''

# ── Adapted template (text-only: remove IMG, remove latest_reminder) ──
ADAPTED_TEMPLATE = r'''{#- BaiZe chat template — adapted from DeepSeek-V4.1-Flash official chat_template.jinja
    (https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/resolve/main/chat_template.jinja,
     ported from encoding/encoding.py).

    Adaptations for BaiZe (text-only model, DeepSeek V4 tokenizer lineage):
      1. Removed IMG (<｜deepseek_image｜>) variable and all image-block branches
         (BaiZe is text-only; image content blocks now raise).
      2. Removed latest_reminder role (not needed for basic text multi-turn chat).
      3. All role markers use full-width ｜ (U+FF5C) and ▁ (U+2581) — identical to
         BaiZe tokenizer's added_tokens_decoder, no character substitution needed.
      4. BOS/EOS are hardcoded as string literals in the template, so they render
         correctly regardless of config.json bos_token_id/eos_token_id fields.

    Token IDs verified against hf_iter_480000/tokenizer_config.json:
      <｜begin▁of▁sentence｜> = 0 (BOS)
      <｜end▁of▁sentence｜>   = 1 (EOS)
      <｜▁pad▁｜>              = 2 (PAD)
      <｜System｜>             = 128799
      <｜User｜>               = 128803
      <｜Assistant｜>          = 128804
      <think>                  = 128821
      </think>                 = 128822
      ｜DSML｜                 = 128825
      <｜action｜> etc.        = 128829–128845

    Extra kwargs: thinking_mode ("thinking" | "chat", default "thinking"; enable_thinking=true/false
    is accepted as an alias), drop_thinking (default true), reasoning_effort (int in [1, 100] or
    "low"/"medium"/"high"/"max", default "high"). Assistant reasoning is read from reasoning_content,
    or from thinking as an alias. -#}
{%- set DSML = "｜DSML｜" -%}

{%- if thinking_mode is not defined -%}
    {%- set thinking_mode = "chat" if (enable_thinking is defined and enable_thinking is not none and not enable_thinking) else "thinking" -%}
{%- endif -%}
{%- if thinking_mode not in ["chat", "thinking"] -%}
    {{- raise_exception("Invalid thinking_mode `" ~ thinking_mode ~ "`, should be \"chat\" or \"thinking\"") -}}
{%- endif -%}
{%- if drop_thinking is not defined -%}{%- set drop_thinking = true -%}{%- endif -%}
{%- if add_generation_prompt is not defined -%}{%- set add_generation_prompt = false -%}{%- endif -%}
{%- if tools is not defined -%}{%- set tools = none -%}{%- endif -%}

{%- if reasoning_effort is not defined or reasoning_effort is none -%}{%- set reasoning_effort = "high" -%}{%- endif -%}
{%- set effort_map = {"low": 50, "medium": 62, "high": 75, "max": 100} -%}
{%- if reasoning_effort is string and reasoning_effort in effort_map -%}
    {%- set budget = effort_map[reasoning_effort] -%}
{%- elif reasoning_effort is integer and 1 <= reasoning_effort <= 100 -%}
    {%- set budget = reasoning_effort -%}
{%- else -%}
    {{- raise_exception("Invalid reasoning effort: " ~ reasoning_effort ~ ", should be int within [1,100] or one of \"low\", \"medium\", \"high\", \"max\"") -}}
{%- endif -%}

{#- Text of content blocks joined by blank lines; image blocks raise (text-only model). -#}
{%- macro joined_text(blocks) -%}
    {%- set jt = namespace(parts=[]) -%}
    {%- for b in blocks -%}
        {%- if b.type == "text" -%}
            {%- set jt.parts = jt.parts + [b.text or ""] -%}
        {%- elif b.type in ["image", "image_url"] -%}
            {{- raise_exception("BaiZe is a text-only model; image content blocks are not supported") -}}
        {%- endif -%}
    {%- endfor -%}
    {{- jt.parts | join("\n\n") -}}
{%- endmacro -%}

{#- Splits/validates "ns::name" against an explicit namespace and returns the qualified name. -#}
{%- macro qualified_name(name, ns) -%}
    {%- if ns is mapping -%}{%- set ns = ns.name -%}{%- endif -%}
    {%- set parts = name.split("::", 1) -%}
    {%- if parts | length == 2 -%}
        {%- if ns is not none and ns != parts[0] -%}{{- raise_exception("Conflicting tool namespaces: " ~ ns ~ " != " ~ parts[0]) -}}{%- endif -%}
        {%- set ns = parts[0] -%}
        {%- set name = parts[1] -%}
    {%- endif -%}
    {%- if "::" in name -%}{{- raise_exception("Tool name must not contain '::': " ~ name) -}}{%- endif -%}
    {%- if ns is not none and "::" in ns -%}{{- raise_exception("Tool namespace must not contain '::': " ~ ns) -}}{%- endif -%}
    {{- name if ns is none else ns ~ "::" ~ name -}}
{%- endmacro -%}

{%- macro render_tools(tool_list) -%}
    {%- set ts = namespace(schemas=[]) -%}
    {%- for tool in tool_list -%}
        {%- set fn = tool.function if tool.function is defined else tool -%}
        {%- set ns = tool.namespace if tool.namespace is defined and tool.namespace is not none else fn.get("namespace") -%}
        {%- set schema = namespace(d={}) -%}
        {%- for k, v in fn.items() if k != "namespace" -%}{%- set schema.d = dict(schema.d, **{k: v}) -%}{%- endfor -%}
        {%- set schema.d = dict(schema.d, name=qualified_name(fn.name, ns)) -%}
        {%- if ns is mapping and ns.description -%}
            {%- set schema.d = dict(schema.d, description=ns.description ~ "\n" ~ (fn.description or "")) -%}
        {%- endif -%}
        {%- set ts.schemas = ts.schemas + [schema.d | tojson] -%}
    {%- endfor -%}
    {{- "## Tools\n\nYou have access to a set of tools to help answer the user's question. You can invoke tools by writing a \"<｜DSML｜ calls>\" block like the following:\n\n<｜DSML｜ calls>\n<｜DSML｜ invoke name=\"$TOOL_NAME\">\n<｜DSML｜ parameter name=\"$PARAMETER_NAME\" string=\"true|false\">$PARAMETER_VALUE</｜DSML｜ parameter>\n...\n</｜DSML｜ invoke>\n<｜DSML｜ invoke name=\"$TOOL_NAME2\">\n...\n</｜DSML｜ invoke>\n</｜DSML｜ calls>\n\nString parameters should be specified as is and set `string=\"true\"`. For all other types (numbers, booleans, arrays, objects), pass the value in JSON format and set `string=\"false\"`.\n\nIf thinking_mode is enabled (triggered by <think>), you MUST output your complete reasoning inside <think>...</think> BEFORE any tool calls or final response.\n\nOtherwise, output directly after </think> with tool calls or final response.\n\n### Available Tool Schemas\n\n" -}}
    {{- ts.schemas | join("\n") -}}
    {{- "\n\nYou MUST strictly follow the above defined tool name and parameter schemas to invoke tool calls.\n" -}}
{%- endmacro -%}

{#- 1. Merge tool results (and consecutive user turns) into user messages made of content blocks. -#}
{%- set mns = namespace(list=[]) -%}
{%- for msg in messages -%}
    {%- set content = msg.get("content") -%}
    {%- set is_blocks = content is iterable and content is not string and content is not mapping -%}
    {%- set rc = msg.reasoning_content if msg.get("reasoning_content") is not none else msg.get("thinking") -%}
    {%- set prev = mns.list[-1] if mns.list else none -%}
    {%- if msg.role == "tool" -%}
        {%- set tblock = {"type": "tool_result", "tool_use_id": msg.get("tool_call_id", ""), "content": joined_text(content) if is_blocks else msg.get("content", "")} -%}
        {%- if prev is not none and prev.role == "user" -%}
            {%- set mns.list = mns.list[:-1] + [dict(prev, content_blocks=prev.content_blocks + [tblock])] -%}
        {%- else -%}
            {%- set mns.list = mns.list + [{"role": "user", "content_blocks": [tblock]}] -%}
        {%- endif -%}
    {%- elif msg.role == "user" -%}
        {%- set blocks = content if is_blocks else [{"type": "text", "text": content or ""}] -%}
        {%- if prev is not none and prev.role == "user" and prev.get("task") is none -%}
            {%- set mns.list = mns.list[:-1] + [dict(prev, content_blocks=prev.content_blocks + blocks)] -%}
        {%- else -%}
            {%- set mns.list = mns.list + [dict(msg, content_blocks=blocks)] -%}
        {%- endif -%}
    {%- else -%}
        {%- set mns.list = mns.list + [msg] -%}
    {%- endif -%}
{%- endfor -%}

{#- Top-level tools attach to a leading system message, or to a new empty one. -#}
{%- if tools -%}
    {%- if mns.list and mns.list[0].role == "system" -%}
        {%- if not mns.list[0].get("tools") -%}{%- set mns.list = [dict(mns.list[0], tools=tools)] + mns.list[1:] -%}{%- endif -%}
    {%- else -%}
        {%- set mns.list = [{"role": "system", "content": "", "tools": tools}] + mns.list -%}
    {%- endif -%}
{%- endif -%}

{#- 2. Reorder tool results to match the tool_calls order of the preceding assistant message. -#}
{%- set sns = namespace(list=[], ids=[]) -%}
{%- for m in mns.list -%}
    {%- if m.role == "assistant" and m.get("tool_calls") -%}
        {%- set sns.ids = [] -%}
        {%- for tc in m.tool_calls -%}
            {%- set sns.ids = sns.ids + [tc.get("id") or tc.get("function", {}).get("id", "")] -%}
        {%- endfor -%}
        {%- set sns.list = sns.list + [m] -%}
    {%- elif m.role == "user" and m.content_blocks -%}
        {%- set tb = namespace(blocks=[]) -%}
        {%- for b in m.content_blocks if b.type == "tool_result" -%}
            {%- set order = namespace(idx=0) -%}
            {%- for tc_id in sns.ids -%}
                {%- if tc_id and tc_id == b.get("tool_use_id", "") -%}{%- set order.idx = loop.index0 -%}{%- endif -%}
            {%- endfor -%}
            {%- set tb.blocks = tb.blocks + [dict(b, _order=order.idx)] -%}
        {%- endfor -%}
        {%- if tb.blocks | length > 1 -%}
            {%- set sorted_blocks = tb.blocks | sort(attribute="_order") -%}
            {%- set rb = namespace(blocks=[], i=0) -%}
            {%- for b in m.content_blocks -%}
                {%- if b.type == "tool_result" -%}
                    {%- set rb.blocks = rb.blocks + [sorted_blocks[rb.i]] -%}
                    {%- set rb.i = rb.i + 1 -%}
                {%- else -%}
                    {%- set rb.blocks = rb.blocks + [b] -%}
                {%- endif -%}
            {%- endfor -%}
            {%- set sns.list = sns.list + [dict(m, content_blocks=rb.blocks)] -%}
        {%- else -%}
            {%- set sns.list = sns.list + [m] -%}
        {%- endif -%}
    {%- else -%}
        {%- set sns.list = sns.list + [m] -%}
    {%- endif -%}
{%- endfor -%}
{%- set msgs = sns.list -%}

{#- Mid-conversation system messages count as user turns. Tools anywhere disable drop_thinking. -#}
{%- set state = namespace(last_user=-1, has_tools=false) -%}
{%- for m in msgs -%}
    {%- if m.role == "user" or (m.role == "system" and loop.index0 > 0) -%}{%- set state.last_user = loop.index0 -%}{%- endif -%}
    {%- if m.get("tools") -%}{%- set state.has_tools = true -%}{%- endif -%}
{%- endfor -%}
{%- set effective_drop = drop_thinking and not state.has_tools -%}
{%- set thinking = thinking_mode == "thinking" -%}

{{- "<｜begin▁of▁sentence｜>" -}}
{#- 3. Render each message. -#}
{%- for m in msgs -%}
    {%- set idx = loop.index0 -%}
    {%- set content = m.get("content") -%}
    {%- if content is iterable and content is not string and content is not mapping -%}{%- set content = joined_text(content) -%}{%- endif -%}

    {%- if idx == 0 -%}
        {%- if thinking or m.role == "system" -%}{{- "<｜System｜>" -}}{%- endif -%}
        {%- if thinking -%}{{- "Reasoning Effort: " ~ budget ~ " (range 1-100, the higher the value, the more thorough the reasoning)\n\n" -}}{%- endif -%}
    {%- endif -%}

    {%- if m.role == "system" -%}
        {%- if idx > 0 -%}{{- "<｜System｜>" -}}{%- endif -%}
        {{- content or "" -}}
        {%- if m.get("tools") -%}{{- "\n\n" ~ render_tools(m.tools) -}}{%- endif -%}
        {%- if m.get("response_format") -%}
            {{- "\n\n## Response Format:\n\nYou MUST strictly adhere to the following schema to reply:\n" ~ (m.response_format | tojson) -}}
        {%- endif -%}

    {%- elif m.role == "user" -%}
        {{- "<｜User｜>" -}}
        {%- set up = namespace(parts=[]) -%}
        {%- for b in m.content_blocks -%}
            {%- if b.type == "text" -%}
                {%- set up.parts = up.parts + [b.text or ""] -%}
            {%- elif b.type in ["image", "image_url"] -%}
                {{- raise_exception("BaiZe is a text-only model; image content blocks are not supported") -}}
            {%- elif b.type == "tool_result" -%}
                {%- set tc = b.get("content", "") -%}
                {%- if tc is iterable and tc is not string and tc is not mapping -%}
                    {%- set sub = namespace(parts=[]) -%}
                    {%- for s in tc -%}
                        {%- if s.type == "text" -%}{%- set sub.parts = sub.parts + [s.get("text", "")] -%}
                        {%- elif s.type in ["image", "image_url"] -%}
                            {{- raise_exception("BaiZe is a text-only model; image content blocks are not supported") -}}
                        {%- else -%}{%- set sub.parts = sub.parts + ["[Unsupported " ~ s.type ~ "]"] -%}
                        {%- endif -%}
                    {%- endfor -%}
                    {%- set tc = sub.parts | join("\n\n") -%}
                {%- endif -%}
                {%- set up.parts = up.parts + ["<tool_result>" ~ tc ~ "</tool_result>"] -%}
            {%- else -%}
                {%- set up.parts = up.parts + ["[Unsupported " ~ b.type ~ "]"] -%}
            {%- endif -%}
        {%- endfor -%}
        {{- up.parts | join("\n\n") -}}

    {%- elif m.role == "assistant" -%}
        {%- set prev_has_task = idx > 0 and msgs[idx - 1].get("task") is not none -%}
        {%- if thinking and not prev_has_task and (not effective_drop or idx > state.last_user) -%}
            {{- ((m.reasoning_content if m.get("reasoning_content") is not none else m.get("thinking")) or "") ~ "<think>" -}}
        {%- endif -%}
        {{- content or "" -}}
        {%- if m.get("tool_calls") -%}
            {%- set tcs = namespace(lines=[]) -%}
            {%- for tc in m.tool_calls -%}
                {%- set fn = tc.function -%}
                {%- set params = namespace(lines=[]) -%}
                {%- set args = fn.arguments if fn.arguments is mapping else {"arguments": fn.arguments} -%}
                {%- for k, v in args.items() -%}
                    {%- set params.lines = params.lines + ["<" ~ DSML ~ " parameter name=\"" ~ k ~ "\" string=\"" ~ ("true" if v is string else "false") ~ "\">" ~ (v if v is string else v | tojson) ~ "</" ~ DSML ~ " parameter>"] -%}
                {%- endfor -%}
                {%- set name = qualified_name(fn.name, tc.get("namespace") or fn.get("namespace")) -%}
                {%- set tcs.lines = tcs.lines + ["<" ~ DSML ~ " invoke name=\"" ~ name ~ "\">\n" ~ params.lines | join("\n") ~ "\n</" ~ DSML ~ " invoke>"] -%}
            {%- endfor -%}
            {{- "\n\n<" ~ DSML ~ " calls>\n" ~ tcs.lines | join("\n") ~ "\n</" ~ DSML ~ " calls>" -}}
        {%- endif -%}
        {%- if not m.get("wo_eos", false) -%}{{- "<｜end▁of▁sentence｜>" -}}{%- endif -%}

    {%- else -%}
        {{- raise_exception("Unknown role: " ~ m.role) -}}
    {%- endif -%}

    {#- Transition tokens, only when the next message is an assistant turn or this is the last one. -#}
    {%- if loop.last or msgs[idx + 1].role == "assistant" -%}
        {%- set task = m.get("task") -%}
        {%- if task is not none -%}
            {%- set task_tokens = {"action": "<｜action｜>", "query": "<｜query｜>", "authority": "<｜authority｜>", "domain": "<｜domain｜>", "title": "<｜title｜>", "read_url": "<｜read_url｜>"} -%}
            {%- if task not in task_tokens -%}{{- raise_exception("Invalid task: '" ~ task ~ "'") -}}{%- endif -%}
            {%- if task == "action" -%}{{- "<｜Assistant｜>" ~ ("<think>" if thinking else "</think>") -}}{%- endif -%}
            {{- task_tokens[task] -}}
        {%- elif (m.role == "user" or (m.role == "system" and idx > 0)) and (add_generation_prompt or not loop.last) -%}
            {{- "<｜Assistant｜>" ~ ("<think>" if thinking and (not effective_drop or idx >= state.last_user) else "</think>") -}}
        {%- endif -%}
    {%- endif -%}
{%- endfor -%}
'''


def save_blueprint():
    """Save the official DeepSeek-V4.1-Flash template as blueprint."""
    out = RUN_DIR / "chat_template_deepseek_v41.jinja"
    header = (
        "{#- Blueprint: official DeepSeek-V4.1-Flash chat_template.jinja\n"
        "    Source: https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/resolve/main/chat_template.jinja\n"
        "    Ported from encoding/encoding.py in the DeepSeek model repo.\n"
        "    This is the VERBATIM official template, saved for reference.\n"
        "    The adapted version (for BaiZe text-only) is embedded in install_chat_template.py\n"
        "    as ADAPTED_TEMPLATE and written into tokenizer_config.json chat_template field. -#}\n"
    )
    out.write_text(header + OFFICIAL_TEMPLATE, encoding="utf-8")
    print(f"  ok blueprint saved: {out} ({out.stat().st_size} bytes)")


def fix_token_ids(config_path, generation_config_path):
    """Fix bos/eos/pad token id misalignment.

    added_tokens_decoder: 0=BOS, 1=EOS, 2=PAD
    config.json had:      bos=1, eos=2, pad=0  (WRONG)
    Fix to:               bos=0, eos=1, pad=2
    """
    # config.json
    with open(config_path, "r") as f:
        config = json.load(f)
    old_bos = config.get("bos_token_id")
    old_eos = config.get("eos_token_id")
    old_pad = config.get("pad_token_id")
    config["bos_token_id"] = 0
    config["eos_token_id"] = 1
    config["pad_token_id"] = 2
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print(f"  ok config.json: bos {old_bos}→0, eos {old_eos}→1, pad {old_pad}→2")

    # generation_config.json
    if os.path.exists(generation_config_path):
        with open(generation_config_path, "r") as f:
            gen_cfg = json.load(f)
        gen_cfg["bos_token_id"] = 0
        gen_cfg["eos_token_id"] = 1
        gen_cfg["pad_token_id"] = 2
        with open(generation_config_path, "w") as f:
            json.dump(gen_cfg, f, indent=2, ensure_ascii=False)
        print(f"  ok generation_config.json: bos→0, eos→1, pad→2")


def fix_special_tokens_map(stm_path):
    """Fix special_tokens_map.json.

    bos_token: <｜begin▁of▁sentence｜>  (was correct)
    eos_token: was EMPTY → fix to <｜end▁of▁sentence｜>
    pad_token: was <｜end▁of▁sentence｜> → fix to <｜▁pad▁｜>
    """
    with open(stm_path, "r") as f:
        stm = json.load(f)
    stm["bos_token"] = {"content": "<｜begin▁of▁sentence｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
    stm["eos_token"] = {"content": "<｜end▁of▁sentence｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
    stm["pad_token"] = {"content": "<｜▁pad▁｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
    with open(stm_path, "w") as f:
        json.dump(stm, f, indent=2, ensure_ascii=False)
    print(f"  ok special_tokens_map.json: bos/eos/pad content fixed")


def install_chat_template(tc_path):
    """Write chat_template into tokenizer_config.json."""
    with open(tc_path, "r") as f:
        tc = json.load(f)
    tc["chat_template"] = ADAPTED_TEMPLATE
    with open(tc_path, "w") as f:
        json.dump(tc, f, indent=2, ensure_ascii=False)
    print(f"  ok tokenizer_config.json: chat_template installed ({len(ADAPTED_TEMPLATE)} chars)")


def process_checkpoint(ckpt_dir):
    """Apply all fixes to a single HF checkpoint directory."""
    ckpt_dir = Path(ckpt_dir)
    print(f"\n{'='*60}\n  Processing: {ckpt_dir.name}\n{'='*60}")

    tc_path = ckpt_dir / "tokenizer_config.json"
    stm_path = ckpt_dir / "special_tokens_map.json"
    config_path = ckpt_dir / "config.json"
    gen_cfg_path = ckpt_dir / "generation_config.json"

    if not tc_path.exists():
        print(f"  SKIP: {tc_path} not found")
        return

    install_chat_template(tc_path)
    fix_special_tokens_map(stm_path)
    fix_token_ids(config_path, gen_cfg_path)
    print(f"  Done: {ckpt_dir.name}")


def update_source_tokenizer():
    """Update the source tokenizer dir so future conversions get the template."""
    print(f"\n{'='*60}\n  Updating source tokenizer: {SRC_TOK_DIR}\n{'='*60}")
    tc_path = SRC_TOK_DIR / "tokenizer_config.json"
    stm_path = SRC_TOK_DIR / "special_tokens_map.json"
    if tc_path.exists():
        install_chat_template(tc_path)
    if stm_path.exists():
        fix_special_tokens_map(stm_path)
    print(f"  Done: source tokenizer updated")


def update_conversion_script():
    """Update convert_mcore_to_hf.py to fix token ids and inject chat_template."""
    script_path = CONV_SCRIPT
    with open(script_path, "r") as f:
        content = f.read()

    # Fix 1: bos/eos/pad in HYBRID_CONFIG
    old_ids = '"pad_token_id": 0, "bos_token_id": 1, "eos_token_id": 2,'
    new_ids = '"pad_token_id": 2, "bos_token_id": 0, "eos_token_id": 1,'
    if old_ids in content:
        content = content.replace(old_ids, new_ids)
        print("  ok HYBRID_CONFIG: pad/bos/eos ids fixed (0/1/2 → 2/0/1)")
    else:
        print("  WARN: HYBRID_CONFIG old_ids pattern not found (may already be fixed)")

    # Fix 2: generation_config in save_hf_checkpoint
    old_gen = '"bos_token_id": config.get("bos_token_id", 1),\n        "eos_token_id": config.get("eos_token_id", 2),\n        "pad_token_id": config.get("pad_token_id", 0),'
    new_gen = '"bos_token_id": config.get("bos_token_id", 0),\n        "eos_token_id": config.get("eos_token_id", 1),\n        "pad_token_id": config.get("pad_token_id", 2),'
    if old_gen in content:
        content = content.replace(old_gen, new_gen)
        print("  ok generation_config defaults fixed")
    else:
        print("  WARN: generation_config old pattern not found (may already be fixed)")

    # Fix 3: Add chat_template injection after tokenizer file copy
    old_copy = '            shutil.copy(src, os.path.join(output_dir, fname))\n            print(f"  ok {fname}")'
    new_copy = '''            shutil.copy(src, os.path.join(output_dir, fname))
            print(f"  ok {fname}")
    # Inject DeepSeek-V4.1-Flash chat template into tokenizer_config.json
    tc_out = os.path.join(output_dir, "tokenizer_config.json")
    if os.path.exists(tc_out):
        _CHAT_TEMPLATE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "run", "pretrain", "chat_template_deepseek_v41_adapted.jinja")
        if os.path.exists(_CHAT_TEMPLATE_PATH):
            with open(tc_out, "r") as _f:
                _tc = json.load(_f)
            with open(_CHAT_TEMPLATE_PATH, "r") as _f:
                _tc["chat_template"] = _f.read()
            with open(tc_out, "w") as _f:
                json.dump(_tc, _f, indent=2, ensure_ascii=False)
            print("  ok chat_template injected from adapted jinja")
    # Fix special_tokens_map.json bos/eos/pad
    stm_out = os.path.join(output_dir, "special_tokens_map.json")
    if os.path.exists(stm_out):
        with open(stm_out, "r") as _f:
            _stm = json.load(_f)
        _stm["bos_token"] = {"content": "<｜begin▁of▁sentence｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
        _stm["eos_token"] = {"content": "<｜end▁of▁sentence｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
        _stm["pad_token"] = {"content": "<｜▁pad▁｜>", "lstrip": False, "normalized": False, "rstrip": False, "single_word": False}
        with open(stm_out, "w") as _f:
            json.dump(_stm, _f, indent=2, ensure_ascii=False)
        print("  ok special_tokens_map.json bos/eos/pad fixed")'''
    if old_copy in content:
        content = content.replace(old_copy, new_copy)
        print("  ok conversion script: chat_template injection added")
    else:
        print("  WARN: copy pattern not found in conversion script")

    with open(script_path, "w") as f:
        f.write(content)
    print(f"  ok conversion script updated: {script_path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Install DeepSeek-V4.1-Flash chat template into BaiZe HF checkpoints")
    parser.add_argument("--ckpt", type=str, default=None,
                        help="Specific checkpoint dir (e.g. hf_iter_480000). Default: all hf_iter_* dirs.")
    parser.add_argument("--all", action="store_true",
                        help="Process all hf_iter_* checkpoints")
    parser.add_argument("--source-only", action="store_true",
                        help="Only update source tokenizer + conversion script, no checkpoints")
    args = parser.parse_args()

    # Step 1: Save blueprint
    print("\n[1] Saving official DeepSeek-V4.1-Flash template as blueprint...")
    save_blueprint()

    # Step 2: Save adapted template as standalone jinja (for conversion script)
    adapted_path = RUN_DIR / "chat_template_deepseek_v41_adapted.jinja"
    adapted_path.write_text(ADAPTED_TEMPLATE, encoding="utf-8")
    print(f"  ok adapted template saved: {adapted_path} ({adapted_path.stat().st_size} bytes)")

    # Step 3: Update source tokenizer + conversion script
    print("\n[2] Updating source tokenizer + conversion script...")
    update_source_tokenizer()
    update_conversion_script()

    # Step 4: Process checkpoints
    if args.source_only:
        print("\n[3] Skipping checkpoints (--source-only)")
        return

    print("\n[3] Processing HF checkpoints...")
    if args.ckpt:
        process_checkpoint(NEMO_DIR / args.ckpt)
    elif args.all:
        for d in sorted(NEMO_DIR.iterdir()):
            if d.is_dir() and d.name.startswith("hf_iter_"):
                process_checkpoint(d)
    else:
        # Default: process latest checkpoint only
        hf_dirs = sorted([d for d in NEMO_DIR.iterdir() if d.is_dir() and d.name.startswith("hf_iter_")],
                        key=lambda d: int(d.name.replace("hf_iter_", "")))
        if hf_dirs:
            latest = hf_dirs[-1]
            print(f"  (latest checkpoint: {latest.name})")
            process_checkpoint(latest)
        else:
            print("  No hf_iter_* directories found")

    print("\nDone!")


if __name__ == "__main__":
    main()
