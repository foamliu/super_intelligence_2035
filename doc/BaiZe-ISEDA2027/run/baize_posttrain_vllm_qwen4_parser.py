# SPDX-License-Identifier: Apache-2.0
"""Qwen4 tool-call parser for vLLM serving endpoint.

Qwen4-35B-A3B uses XML-format tool calls wrapped in <tool_call> tags:
  <tool_call>
  <function=func_name>
  <parameter=param_name>param_value</parameter>
  </function>
  </tool_call>

Registered as "qwen4" in vLLM ToolParserManager.
Usage: --tool-call-parser qwen4
"""
import ast
import json
import re
from typing import Dict, List, Sequence, Union

from vllm.entrypoints.generate.base.protocol import (
    DeltaMessage, DeltaToolCall, DeltaFunctionCall,
    ExtractedToolCallInformation, FunctionCall, ToolCall)
from vllm.entrypoints.openai.chat_completion.protocol import ChatCompletionRequest
from vllm.tool_parsers.abstract_tool_parser import (
    ToolParser, ToolParserManager)
from vllm.logger import init_logger
from vllm.utils import random_uuid

logger = init_logger(__name__)

FUNCTION_CALL_REGEX = re.compile(
    r'<function=([^>]+)>(.+?)</function>', re.DOTALL)

PARAM_REGEX = re.compile(
    r'<parameter=([^>]+)>(.*?)</parameter>',
    re.DOTALL)


def _convert_param_value(raw_value: str) -> object:
    raw_value = raw_value.strip()
    if not raw_value:
        return raw_value
    if raw_value.lower() in ("true", "false"):
        return raw_value.lower() == "true"
    try:
        return int(raw_value)
    except ValueError:
        pass
    try:
        return float(raw_value)
    except ValueError:
        pass
    if raw_value.startswith(("{", "[")):
        try:
            return json.loads(raw_value)
        except json.JSONDecodeError:
            pass
        try:
            return ast.literal_eval(raw_value)
        except (ValueError, SyntaxError):
            pass
    return raw_value


def _parse_function_block(func_name: str, body: str) -> Dict[str, object]:
    args: Dict[str, object] = {}
    for match in PARAM_REGEX.finditer(body):
        param_name = match.group(1)
        param_value = match.group(2)
        args[param_name] = _convert_param_value(param_value)
    return args


@ToolParserManager.register_module("qwen4")
class Qwen4ToolParser(ToolParser):

    def __init__(self, tokenizer, tools=None):
        super().__init__(tokenizer, tools)
        self.current_tool_id: int = -1

    def extract_tool_calls(
        self,
        model_output: str,
        request: ChatCompletionRequest,
    ) -> ExtractedToolCallInformation:
        if "<function=" not in model_output:
            return ExtractedToolCallInformation(
                tools_called=False, tool_calls=[],
                content=model_output if model_output else None)
        try:
            tool_calls: List[ToolCall] = []
            for match in FUNCTION_CALL_REGEX.finditer(model_output):
                func_name = match.group(1).strip()
                func_body = match.group(2)
                args = _parse_function_block(func_name, func_body)
                tool_calls.append(ToolCall(
                    type="function",
                    function=FunctionCall(
                        name=func_name,
                        arguments=json.dumps(args, ensure_ascii=False))))
            if not tool_calls:
                return ExtractedToolCallInformation(
                    tools_called=False, tool_calls=[], content=model_output)
            first_func_pos = model_output.find("<function=")
            content_text = model_output[:first_func_pos] if first_func_pos > 0 else ""
            content_text = content_text.strip()
            return ExtractedToolCallInformation(
                tools_called=True, tool_calls=tool_calls,
                content=content_text if content_text else None)
        except Exception:
            logger.exception("Error extracting Qwen4 tool calls.")
            return ExtractedToolCallInformation(
                tools_called=False, tool_calls=[], content=model_output)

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
        if "<function=" not in current_text:
            return DeltaMessage(content=delta_text)
        current_closes = current_text.count("</function>")
        prev_closes = previous_text.count("</function>")
        if current_closes > prev_closes:
            try:
                tool_calls_raw = []
                for match in FUNCTION_CALL_REGEX.finditer(current_text):
                    func_name = match.group(1).strip()
                    func_body = match.group(2)
                    args = _parse_function_block(func_name, func_body)
                    tool_calls_raw.append({
                        "name": func_name,
                        "arguments": json.dumps(args, ensure_ascii=False)})
                if tool_calls_raw:
                    self.current_tool_id = current_closes - 1
                    last_call = tool_calls_raw[-1]
                    if len(self.prev_tool_call_arr) <= self.current_tool_id:
                        self.prev_tool_call_arr.append({})
                    if len(self.streamed_args_for_tool) <= self.current_tool_id:
                        self.streamed_args_for_tool.append("")
                    try:
                        parsed_args = json.loads(last_call["arguments"])
                    except (json.JSONDecodeError, TypeError):
                        parsed_args = {}
                    tool_call_id = f"chatcmpl-tool-{random_uuid()}"
                    self.prev_tool_call_arr[self.current_tool_id] = {
                        "name": last_call["name"],
                        "arguments": parsed_args,
                        "id": tool_call_id}
                    self.streamed_args_for_tool[self.current_tool_id] = \
                        last_call["arguments"]
                    return DeltaMessage(
                        tool_calls=[DeltaToolCall(
                            index=self.current_tool_id,
                            id=tool_call_id,
                            type="function",
                            function=DeltaFunctionCall(
                                name=last_call["name"],
                                arguments=last_call["arguments"]))])
            except Exception:
                logger.debug("Error parsing streaming Qwen4 tool call")
        if "<function=" in current_text and "</function>" not in current_text:
            return None
        return DeltaMessage(content=delta_text)
