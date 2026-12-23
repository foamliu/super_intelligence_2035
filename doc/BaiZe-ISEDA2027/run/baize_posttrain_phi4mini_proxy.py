#!/usr/bin/env python3
"""Phi-4-mini tool-call proxy server.

Sits between cline (OpenAI-compatible client) and vLLM serving Phi-4-mini.
Converts text-based tool calls to structured OpenAI tool_calls format,
because Phi-4-mini-instruct does not reliably emit <|tool_call|> special tokens
through vLLM's native tool-call parser.

Flow:
  cline --[tools]--> proxy --[no tools, text system prompt]--> vLLM :8097
  vLLM --[text response]--> proxy --[parsed tool_calls]--> cline

Usage:
  python3 baize_posttrain_phi4mini_proxy.py --upstream http://127.0.0.1:8097 --port 8090
"""

import argparse
import asyncio
import json
import re
import sys
import time
import uuid
from typing import Any

import aiohttp
from aiohttp import web

# ── Tool-call text format ──────────────────────────────────────────────
# We instruct the model to wrap tool calls in <tool_call>...</tool_call> text tags.
# (NOT the special token <|tool_call|> — plain text tags that the model can
#  generate reliably as regular text.)

TOOL_CALL_TAG_RE = re.compile(
    r'<tool_call>\s*(\{.*?\})\s*</tool_call>', re.DOTALL)

# Fallback: bare JSON with "name" key (model sometimes outputs without tags)
BARE_JSON_RE = re.compile(
    r'\{[^{}]*"name"\s*:\s*"[^"]+"[^{}]*\}', re.DOTALL)

# Fallback: ```json ... ``` blocks containing "name"
JSON_CODEBLOCK_RE = re.compile(
    r'```(?:json)?\s*\n(\{[^`]*?"name"[^`]*?\})\s*\n```', re.DOTALL)


def build_tool_system_prompt(tools: list, tool_choice: Any = "auto") -> str:
    """Convert OpenAI tools array to a text system prompt."""
    lines = [
        "You are a helpful coding assistant with access to tools.",
        "",
        "## How to call tools",
        "When you need to call a tool, output EXACTLY this format (as plain text, no code blocks):",
        '<tool_call>{"name": "tool_name", "arguments": {"arg1": "value1"}}</tool_call>',
        "",
        "Rules:",
        "- Output the tool_call tag and nothing else when calling a tool.",
        "- The arguments must be valid JSON matching the tool's parameters.",
        "- After receiving a tool result, continue your work or call another tool.",
        "- You may call multiple tools by outputting multiple <tool_call> tags.",
        "",
        "## Available tools",
    ]
    for tool in tools:
        func = tool.get("function", tool)
        name = func.get("name", "")
        desc = func.get("description", "")
        params = func.get("parameters", {})
        req = params.get("required", [])
        lines.append(f"\n### {name}")
        lines.append(f"{desc}")
        if params.get("properties"):
            for pname, pinfo in params["properties"].items():
                ptype = pinfo.get("type", "any")
                pdesc = pinfo.get("description", "")
                req_mark = " (required)" if pname in req else ""
                lines.append(f"  - {pname} ({ptype}){req_mark}: {pdesc}")
    if tool_choice == "required":
        lines.append("\nIMPORTANT: You MUST call a tool now. Do not respond with only text.")
    return "\n".join(lines)


def parse_tool_calls_from_text(text: str) -> list[dict[str, Any]]:
    """Parse tool calls from model text output using multiple strategies."""
    results: list[dict[str, Any]] = []

    # Strategy 1: <tool_call>...</tool_call> tags
    for m in TOOL_CALL_TAG_RE.finditer(text):
        raw = m.group(1).strip()
        tc = _safe_parse_tc(raw)
        if tc:
            results.append(tc)
    if results:
        return results

    # Strategy 2: JSON code blocks with "name" key
    for m in JSON_CODEBLOCK_RE.finditer(text):
        raw = m.group(1).strip()
        tc = _safe_parse_tc(raw)
        if tc:
            results.append(tc)
    if results:
        return results

    # Strategy 3: bare JSON with "name" key (entire response is JSON)
    stripped = text.strip()
    if stripped.startswith("{"):
        tc = _safe_parse_tc(stripped)
        if tc:
            results.append(tc)
    if results:
        return results

    # Strategy 4: search for any JSON object with "name" key
    for m in BARE_JSON_RE.finditer(text):
        raw = m.group(0).strip()
        tc = _safe_parse_tc(raw)
        if tc:
            results.append(tc)

    return results


def _safe_parse_tc(json_str: str) -> dict[str, Any] | None:
    try:
        obj = json.loads(json_str.strip())
        if "name" in obj:
            args = obj.get("arguments", obj.get("parameters", {}))
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            if not isinstance(args, dict):
                args = {}
            return {"name": obj["name"], "arguments": args}
    except (json.JSONDecodeError, TypeError):
        pass
    return None


def convert_messages_for_upstream(messages: list, tools: list | None) -> list:
    """Convert OpenAI messages with tool_calls/tool role to plain chat format."""
    if not tools:
        return messages

    converted = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        tool_calls = msg.get("tool_calls")

        if role == "assistant" and tool_calls:
            # Convert assistant tool_calls to text
            text_parts = []
            if content:
                text_parts.append(content)
            for tc in tool_calls:
                func = tc.get("function", {})
                name = func.get("name", "")
                args_str = func.get("arguments", "{}")
                try:
                    args = json.loads(args_str) if isinstance(args_str, str) else args_str
                except json.JSONDecodeError:
                    args = {}
                text_parts.append(
                    f'<tool_call>{json.dumps({"name": name, "arguments": args}, ensure_ascii=False)}</tool_call>')
            converted.append({"role": "assistant", "content": "\n".join(text_parts)})

        elif role == "tool":
            # Convert tool result to user message
            tool_call_id = msg.get("tool_call_id", "")
            converted.append({
                "role": "user",
                "content": f"[Tool result for {tool_call_id}]: {content}"
            })

        else:
            converted.append({"role": role, "content": content})

    return converted


# ── HTTP handlers ──────────────────────────────────────────────────────

async def handle_models(request: web.Request) -> web.Response:
    """Pass-through GET /v1/models."""
    upstream = request.app["upstream"]
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{upstream}/v1/models") as resp:
            data = await resp.json()
    return web.json_response(data)


async def handle_chat_completions(request: web.Request) -> web.Response:
    """Intercept POST /v1/chat/completions, convert tools to text, parse response."""
    upstream = request.app["upstream"]
    body = await request.json()
    tools = body.get("tools")
    tool_choice = body.get("tool_choice", "auto")
    stream = body.get("stream", False)
    model = body.get("model", "phi-4-mini")

    if tools:
        # Build tool system prompt
        tool_prompt = build_tool_system_prompt(tools, tool_choice)
        messages = body.get("messages", [])
        # Convert messages (tool_calls, tool role → text)
        messages = convert_messages_for_upstream(messages, tools)
        # Inject/merge tool system prompt
        if messages and messages[0].get("role") == "system":
            messages[0]["content"] = messages[0]["content"] + "\n\n" + tool_prompt
        else:
            messages.insert(0, {"role": "system", "content": tool_prompt})
        body["messages"] = messages
        # Remove tool-related fields
        body.pop("tools", None)
        body.pop("tool_choice", None)

    # Always fetch non-streaming from upstream (simpler parsing)
    body["stream"] = False
    body.pop("stream_options", None)  # vLLM rejects stream_options when stream=False

    timeout = aiohttp.ClientTimeout(total=300)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.post(
                f"{upstream}/v1/chat/completions", json=body
            ) as resp:
                if resp.status != 200:
                    err_text = await resp.text()
                    return web.json_response(
                        {"error": {"message": f"upstream error: {err_text[:500]}", "type": "upstream_error"}},
                        status=resp.status)
                result = await resp.json()
        except asyncio.TimeoutError:
            return web.json_response(
                {"error": {"message": "upstream timeout", "type": "timeout"}},
                status=504)

    if not tools:
        # No tools → pass through (fix stream flag if needed)
        if stream:
            return _make_stream_response(result, model)
        return web.json_response(result)

    # Parse for tool calls
    choices = result.get("choices", [])
    if choices:
        choice = choices[0]
        message = choice.get("message", {})
        content = message.get("content", "") or ""

        tool_calls_parsed = parse_tool_calls_from_text(content)

        if tool_calls_parsed:
            # Convert to structured tool_calls
            tc_list = []
            for i, tc in enumerate(tool_calls_parsed):
                tc_list.append({
                    "id": f"call_{uuid.uuid4().hex[:24]}",
                    "type": "function",
                    "function": {
                        "name": tc["name"],
                        "arguments": json.dumps(tc["arguments"], ensure_ascii=False),
                    },
                    "index": i,
                })
            message["tool_calls"] = tc_list
            message["content"] = None
            choice["finish_reason"] = "tool_calls"
        else:
            # No tool calls found → keep content as-is
            pass

    if stream:
        return await _make_stream_response(request, result, model)
    return web.json_response(result)


async def _make_stream_response(request: web.Request, result: dict, model: str) -> web.StreamResponse:
    """Convert a non-streaming response to SSE stream format."""
    resp = web.StreamResponse(
        status=200,
        headers={
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
    await resp.prepare(request)

    choice = result.get("choices", [{}])[0]
    message = choice.get("message", {})
    finish_reason = choice.get("finish_reason", "stop")
    resp_id = result.get("id", f"chatcmpl-{uuid.uuid4().hex[:24]}")
    created = result.get("created", int(time.time()))
    usage = result.get("usage")

    def mk_chunk(delta, fr=None):
        return {
            "id": resp_id, "object": "chat.completion.chunk",
            "created": created, "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": fr}],
        }

    # First chunk: role
    await resp.write(f"data: {json.dumps(mk_chunk({'role': 'assistant'}))}\n\n".encode())

    # Tool calls or content
    if message.get("tool_calls"):
        for i, tc in enumerate(message["tool_calls"]):
            tc_delta = {
                "tool_calls": [{
                    "index": i,
                    "id": tc["id"],
                    "type": "function",
                    "function": {
                        "name": tc["function"]["name"],
                        "arguments": tc["function"]["arguments"],
                    },
                }]
            }
            await resp.write(f"data: {json.dumps(mk_chunk(tc_delta))}\n\n".encode())
    elif message.get("content"):
        content = message["content"]
        chunk_size = 200
        for j in range(0, len(content), chunk_size):
            text_chunk = content[j:j + chunk_size]
            await resp.write(f"data: {json.dumps(mk_chunk({'content': text_chunk}))}\n\n".encode())

    # Final chunk: finish_reason
    final = mk_chunk({}, fr=finish_reason)
    if usage:
        final["usage"] = usage
    await resp.write(f"data: {json.dumps(final)}\n\n".encode())
    await resp.write(b"data: [DONE]\n\n")

    await resp.write_eof()
    return resp


async def handle_health(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok", "proxy": "phi4mini", "upstream": request.app["upstream"]})


def main():
    parser = argparse.ArgumentParser(description="Phi-4-mini tool-call proxy")
    parser.add_argument("--upstream", default="http://127.0.0.1:8097",
                        help="Upstream vLLM URL (default: http://127.0.0.1:8097)")
    parser.add_argument("--port", type=int, default=8090,
                        help="Listen port (default: 8090)")
    parser.add_argument("--host", default="0.0.0.0",
                        help="Listen host (default: 0.0.0.0)")
    args = parser.parse_args()

    app = web.Application()
    app["upstream"] = args.upstream.rstrip("/")
    app.router.add_get("/v1/models", handle_models)
    app.router.add_post("/v1/chat/completions", handle_chat_completions)
    app.router.add_get("/health", handle_health)

    print(f"Phi-4-mini proxy: listening on {args.host}:{args.port} → upstream {args.upstream}", flush=True)
    web.run_app(app, host=args.host, port=args.port, access_log=None)


if __name__ == "__main__":
    main()
