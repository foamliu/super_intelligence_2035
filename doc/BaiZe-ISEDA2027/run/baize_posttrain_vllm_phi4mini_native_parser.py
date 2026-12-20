# SPDX-License-Identifier: Apache-2.0
"""Phi-4-mini native tool-call parser for vLLM.

Phi-4-mini-instruct uses special tokens for tool calls:
  <|tool_call|>
  {"name": "function_name", "arguments": {"arg1": "value1"}}
  <|/tool_call|>

Also handles fallback formats:
  - functools[...] (the built-in phi4_mini_json format)
  - Bare JSON in code blocks: ```json\n{"name": ...}\n```

Registered as "phi4mini_native" in vLLM ToolParserManager.
Usage: --tool-call-parser phi4mini_native
"""
import json
import re
from typing import Any, Sequence, Union

from vllm.entrypoints.generate.base.protocol import (
    DeltaMessage, DeltaToolCall, DeltaFunctionCall,
    ExtractedToolCallInformation, FunctionCall, ToolCall)
from vllm.entrypoints.openai.chat_completion.protocol import ChatCompletionRequest
from vllm.tool_parsers.abstract_tool_parser import (
    ToolParser, ToolParserManager)
from vllm.logger import init_logger
from vllm.utils import random_uuid

logger = init_logger(__name__)

# Primary: <|tool_call|>...<|/tool_call|>
TOOL_CALL_TAG_REGEX = re.compile(
    r'<\|tool_call\|>\s*(.*?)\s*<\|/tool_call\|>', re.DOTALL)

# Fallback: functools[...]
FUNCTOOLS_REGEX = re.compile(r'functools\[(.*?)\]', re.DOTALL)

# Fallback: ```json ... ``` containing {"name": ...}
JSON_CODEBLOCK_REGEX = re.compile(
    r'```(?:json)?\s*\n\s*(\{[^`]*?"name"[^*]*?\})\s*\n\s*```', re.DOTALL)


def _parse_single_tool_call(json_str: str) -> dict[str, Any] | None:
    try:
        obj = json.loads(json_str.strip())
        if "name" in obj:
            args = obj.get("arguments", obj.get("parameters", {}))
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    pass
            return {"name": obj["name"], "arguments": args}
    except json.JSONDecodeError:
        pass
    return None


def _extract_tool_calls_from_text(text: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    # Primary: <|tool_call|> tags
    for m in TOOL_CALL_TAG_REGEX.finditer(text):
        raw = m.group(1).strip()
        tc = _parse_single_tool_call(raw)
        if tc:
            results.append(tc)
    if results:
        return results

    # Fallback 1: functools[...]
    m = FUNCTOOLS_REGEX.search(text)
    if m:
        inner = m.group(1).strip()
        try:
            arr = json.loads("[" + inner + "]")
            for obj in arr:
                if "name" in obj:
                    args = obj.get("arguments", obj.get("parameters", {}))
                    results.append({"name": obj["name"], "arguments": args})
        except json.JSONDecodeError:
            pass
    if results:
        return results

    # Fallback 2: JSON code blocks with "name" key
    for m in JSON_CODEBLOCK_REGEX.finditer(text):
        raw = m.group(1).strip()
        tc = _parse_single_tool_call(raw)
        if tc:
            results.append(tc)

    return results


@ToolParserManager.register_module("phi4mini_native")
class Phi4MiniNativeToolParser(ToolParser):

    def __init__(self, tokenizer, tools=None):
        super().__init__(tokenizer, tools)
        self.current_tool_id: int = -1
        self.prev_tool_call_arr: list[dict[str, Any]] = []
        self.streamed_args_for_tool: list[str] = []

    def extract_tool_calls(
        self,
        model_output: str,
        request: ChatCompletionRequest,
    ) -> ExtractedToolCallInformation:
        logger.debug("Phi4MiniNative model_output: %s", model_output[:500])

        raw_calls = _extract_tool_calls_from_text(model_output)
        if not raw_calls:
            return ExtractedToolCallInformation(
                tools_called=False, tool_calls=[],
                content=model_output if model_output else None)

        tool_calls: list[ToolCall] = []
        for rc in raw_calls:
            tool_calls.append(ToolCall(
                type="function",
                function=FunctionCall(
                    name=rc["name"],
                    arguments=json.dumps(rc["arguments"], ensure_ascii=False))))

        # Content before the first tool call tag
        first_pos = model_output.find("<|tool_call|>")
        if first_pos < 0:
            first_pos = model_output.find("functools[")
        if first_pos < 0:
            first_pos = len(model_output)
        content_text = model_output[:first_pos].strip() if first_pos > 0 else ""

        return ExtractedToolCallInformation(
            tools_called=True, tool_calls=tool_calls,
            content=content_text if content_text else None)

    def extract_tool_calls_streaming(
        self,
        previous_text: str,
        current_text: str,
        delta_text: str,
        previous_token_ids: Sequence[int],
        current_token_ids: Sequence[int],
        delta_token_ids: Sequence[int],
        request: ChatCompletionRequest,
    ) -> Union[DeltaMessage, None]:
        # Detect new <|/tool_call|> closes
        current_closes = current_text.count("<|/tool_call|>")
        prev_closes = previous_text.count("<|/tool_call|>")

        if current_closes > prev_closes:
            raw_calls = _extract_tool_calls_from_text(current_text)
            if raw_calls:
                self.current_tool_id = current_closes - 1
                last_call = raw_calls[-1]

                if len(self.prev_tool_call_arr) <= self.current_tool_id:
                    self.prev_tool_call_arr.append({})
                if len(self.streamed_args_for_tool) <= self.current_tool_id:
                    self.streamed_args_for_tool.append("")

                args_str = json.dumps(last_call["arguments"], ensure_ascii=False)
                try:
                    parsed_args = json.loads(args_str)
                except (json.JSONDecodeError, TypeError):
                    parsed_args = {}

                tool_call_id = f"chatcmpl-tool-{random_uuid()}"
                self.prev_tool_call_arr[self.current_tool_id] = {
                    "name": last_call["name"],
                    "arguments": parsed_args,
                    "id": tool_call_id}
                self.streamed_args_for_tool[self.current_tool_id] = args_str

                return DeltaMessage(
                    tool_calls=[DeltaToolCall(
                        index=self.current_tool_id,
                        id=tool_call_id,
                        type="function",
                        function=DeltaFunctionCall(
                            name=last_call["name"],
                            arguments=args_str))])

        # If we're inside a tool_call block but haven't closed yet, suppress content
        if "<|tool_call|>" in current_text and "<|/tool_call|>" not in current_text:
            return None

        return DeltaMessage(content=delta_text)
