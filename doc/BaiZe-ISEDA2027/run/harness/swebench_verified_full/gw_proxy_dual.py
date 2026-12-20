#!/usr/bin/env python3
"""Dual-key OpenAI-compatible reverse proxy with automatic 429 failover.

Based on gw_proxy.py. Key difference: supports TWO upstream keys with different
base URLs. On 429 from the primary key, immediately retries with the fallback
key. If both 429, waits 60s and retries from primary.

Env vars:
  GW_API_KEY      - Primary key (project-level)
  GW_UPSTREAM     - Primary upstream base (e.g. http://agi-gateway.cxmt.com/v1)
  GW_API_KEY_2    - Fallback key (personal)
  GW_UPSTREAM_2   - Fallback upstream base (e.g. http://agi-gateway.cxmt.com/token)
  GW_PROXY_PORT   - Listen port (default 9100)
  GW_USAGE_LOG    - Usage sidecar JSONL path
  GW_DUAL_WAIT    - Wait seconds when both keys 429 (default 60)
"""

from __future__ import annotations

import http.client
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse

# --- Primary key config ---
UPSTREAM_1 = os.environ.get("GW_UPSTREAM", "http://agi-gateway.cxmt.com/v1").rstrip("/")
API_KEY_1 = os.environ.get("GW_API_KEY", "")

# --- Fallback key config ---
UPSTREAM_2 = os.environ.get("GW_UPSTREAM_2", "http://agi-gateway.cxmt.com/token").rstrip("/")
API_KEY_2 = os.environ.get("GW_API_KEY_2", "")

LISTEN_HOST = os.environ.get("GW_PROXY_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("GW_PROXY_PORT", "9100"))
READ_TIMEOUT = float(os.environ.get("GW_READ_TIMEOUT", "900"))
DUAL_WAIT = float(os.environ.get("GW_DUAL_WAIT", "60"))

USAGE_LOG = os.environ.get("GW_USAGE_LOG", "/tmp/gw_proxy_dual_usage.jsonl")
_usage_lock = threading.Lock()

# Track which key was last successful (prefer it next time)
_active_key = 1  # 1 or 2
_key_lock = threading.Lock()

# Track 429 state per key to avoid hammering a dead key
_key1_429_until = 0.0
_key2_429_until = 0.0
_429_state_lock = threading.Lock()


def _write_usage_sidecar(path: str, model: str, usage: dict, key_used: int):
    if not usage:
        return
    prompt_toks = usage.get("prompt_tokens") or usage.get("input_tokens") or 0
    completion_toks = usage.get("completion_tokens") or usage.get("output_tokens") or 0
    total_toks = usage.get("total_tokens") or (prompt_toks + completion_toks)
    if not prompt_toks and not completion_toks:
        return
    record = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "ts_epoch": time.time(),
        "path": path,
        "model": model,
        "prompt_tokens": int(prompt_toks),
        "completion_tokens": int(completion_toks),
        "total_tokens": int(total_toks),
        "key": key_used,
    }
    try:
        with _usage_lock:
            with open(USAGE_LOG, "a") as f:
                f.write(json.dumps(record) + "\n")
    except Exception:
        pass


def _parse_429_wait(raw_body: bytes) -> float:
    try:
        text = raw_body.decode("utf-8", "replace")
    except Exception:
        return 5.0
    m = re.search(r'(\d+)\s*秒', text)
    if m:
        return min(float(m.group(1)), 30.0)
    m = re.search(r'(?:retry.after|wait)\s*(\d+)', text, re.IGNORECASE)
    if m:
        return min(float(m.group(1)), 30.0)
    return 5.0


def _parse_upstream(upstream_url: str):
    up = urllib.parse.urlsplit(upstream_url)
    host = up.hostname
    port = up.port or (443 if up.scheme == "https" else 80)
    path_prefix = up.path.rstrip("/")
    scheme = up.scheme
    return scheme, host, port, path_prefix


UP1 = _parse_upstream(UPSTREAM_1)
UP2 = _parse_upstream(UPSTREAM_2)

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length",
    "accept-encoding",
}


def rewrite_chat_body(body: bytes, path: str) -> bytes:
    if not body or "/chat/completions" not in path:
        return body
    try:
        obj = json.loads(body)
    except Exception:
        return body
    msgs = obj.get("messages")
    if not isinstance(msgs, list):
        return body
    out = []
    for m in msgs:
        if isinstance(m, dict) and m.get("role") == "developer":
            m = dict(m)
            m["role"] = "system"
        out.append(m)
    merged = []
    for m in out:
        if (merged and isinstance(m, dict) and isinstance(merged[-1], dict)
                and merged[-1].get("role") == "system"
                and m.get("role") == "system"):
            c1 = merged[-1].get("content", "")
            c2 = m.get("content", "")
            merged[-1]["content"] = f"{c1}\n\n{c2}"
        else:
            merged.append(m)
    obj["messages"] = merged
    _thinking = obj.get("thinking")
    if isinstance(_thinking, dict) and _thinking.get("type") == "adaptive":
        _thinking["type"] = "enabled"
        obj["thinking"] = _thinking
    return json.dumps(obj).encode("utf-8")


# --- Anthropic / Responses translation (same as original gw_proxy.py) ---
# (Imported from original to keep compatibility, but simplified for brevity)
# For now we just need the chat completions path since zhulong/cline uses that.

def _connect(up_config):
    scheme, host, port, _ = up_config
    cls = http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
    return cls(host, port, timeout=READ_TIMEOUT)


def _build_headers(src_headers, api_key):
    headers = {}
    for k, v in src_headers.items():
        if k.lower() in HOP_BY_HOP:
            continue
        headers[k.lower()] = v
    if api_key:
        headers["authorization"] = f"Bearer {api_key}"
    return headers


def _try_upstream(body, src_headers, req_path, want_stream_info=None):
    """Try primary key, fall back to secondary on 429.

    Returns (resp_status, resp_headers, resp_body, key_used) or raises.
    """
    global _key1_429_until, _key2_429_until, _active_key

    for attempt in range(4):  # max 4 attempts: key1 -> key2 -> wait -> key1 -> key2
        now = time.time()

        with _429_state_lock:
            k1_dead = now < _key1_429_until
            k2_dead = now < _key2_429_until

        # Decide which key to try
        with _key_lock:
            prefer = _active_key

        if prefer == 1 and not k1_dead:
            key_to_try = 1
        elif prefer == 2 and not k2_dead:
            key_to_try = 2
        elif not k1_dead:
            key_to_try = 1
        elif not k2_dead:
            key_to_try = 2
        elif k1_dead and k2_dead:
            # Both dead - wait for the sooner recovery
            wait1 = _key1_429_until - now
            wait2 = _key2_429_until - now
            wait = min(wait1, wait2, DUAL_WAIT)
            if wait < 1:
                wait = 1
            sys.stderr.write(f"gw_proxy_dual: both keys 429, waiting {wait:.0f}s\n")
            time.sleep(wait)
            continue
        else:
            # shouldn't happen, but just in case
            key_to_try = 1

        if key_to_try == 1:
            up = UP1
            api_key = API_KEY_1
        else:
            up = UP2
            api_key = API_KEY_2

        # Build upstream path
        _, _, _, path_prefix = up
        if path_prefix and req_path.startswith(path_prefix):
            upstream_path = req_path
        else:
            upstream_path = path_prefix + req_path

        headers = _build_headers(src_headers, api_key)

        try:
            c = _connect(up)
            c.request("POST", upstream_path, body=body, headers=headers)
            resp = c.getresponse()
            raw = resp.read()

            if resp.status == 429:
                wait = _parse_429_wait(raw)
                sys.stderr.write(
                    f"gw_proxy_dual: key{key_to_try} 429 (attempt {attempt+1}), "
                    f"will try other key\n"
                )
                with _429_state_lock:
                    if key_to_try == 1:
                        _key1_429_until = time.time() + wait
                    else:
                        _key2_429_until = time.time() + wait
                # Switch active key to the other one
                with _key_lock:
                    _active_key = 2 if key_to_try == 1 else 1
                c.close()
                continue

            # Success - mark this key as active
            with _key_lock:
                _active_key = key_to_try
            # Clear 429 state for this key
            with _429_state_lock:
                if key_to_try == 1:
                    _key1_429_until = 0
                else:
                    _key2_429_until = 0

            c.close()
            return resp.status, resp.getheaders(), raw, key_to_try

        except Exception as e:
            sys.stderr.write(f"gw_proxy_dual: key{key_to_try} error: {e}\n")
            try:
                c.close()
            except Exception:
                pass
            # Try other key
            with _key_lock:
                _active_key = 2 if key_to_try == 1 else 1
            continue

    # All attempts exhausted
    return 429, [], b'{"error":"both keys 429 after retries"}', 0


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "gw-proxy-dual/1.0"

    def _proxy(self):
        req_path = urllib.parse.urlsplit(self.path).path.rstrip("/")
        if req_path.endswith("/models") and self.command == "GET":
            self._write_json(200, {"models": [{
                "slug": "deepseek-v4-flash",
                "display_name": "DeepSeek V4 Flash",
                "description": "DeepSeek V4 Flash via dual-key gateway",
                "context_window": 131072,
                "reasoning_summary_format": "none",
                "default_reasoning_level": "medium",
                "supported_reasoning_levels": [
                    {"effort": "low", "description": "Fast"},
                    {"effort": "medium", "description": "Balanced"},
                    {"effort": "high", "description": "Deep"},
                ],
                "supports_parallel_tool_calls": True,
                "shell_type": "shell_command",
                "visibility": "list",
                "supported_in_api": True,
                "upgrade": None,
                "priority": 1,
            }]})
            return

        # Handle Anthropic /v1/messages
        if req_path.endswith("/messages"):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length > 0 else b""
            self._proxy_messages(body)
            return

        # Handle OpenAI /v1/responses
        if req_path.endswith("/responses"):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length > 0 else b""
            self._proxy_responses(body)
            return

        # Standard chat completions
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length > 0 else b""
        body = rewrite_chat_body(body, self.path)

        req_path_raw = urllib.parse.urlsplit(self.path).path

        status, headers_list, raw, key_used = _try_upstream(
            body, self.headers, req_path_raw
        )

        # Extract model for usage sidecar
        _req_model = ""
        try:
            _req_obj = json.loads(body)
            _req_model = _req_obj.get("model", "")
        except Exception:
            pass

        # Scan for usage in response
        if status == 200:
            self._forward_response(status, headers_list, raw, req_path_raw, _req_model, key_used)
        else:
            self._write_json(status, json.loads(raw) if raw.startswith(b'{') else {"error": raw.decode("utf-8", "replace")[:2000]})

    def _proxy_messages(self, body: bytes):
        from gw_proxy import messages_to_chat, chat_to_messages_response, synthesize_messages_sse
        try:
            req_obj = json.loads(body)
        except Exception:
            self._write_json(400, {"error": "invalid messages request"})
            return
        want_stream = bool(req_obj.get("stream"))
        chat_body = messages_to_chat(body)

        status, headers_list, raw, key_used = _try_upstream(
            chat_body, self.headers, _UP1[3] + "/v1/chat/completions"
        )

        if status != 200:
            self._write_json(status, {"error": raw.decode("utf-8", "replace")[:2000]})
            return

        chat_obj = json.loads(raw)
        msgs_resp = chat_to_messages_response(chat_obj)
        _chat_usage = chat_obj.get("usage") or {}
        if _chat_usage:
            _write_usage_sidecar("/v1/messages", req_obj.get("model", ""), _chat_usage, key_used)
        if want_stream:
            self._write_sse(synthesize_messages_sse(msgs_resp))
        else:
            self._write_json(200, msgs_resp)

    def _proxy_responses(self, body: bytes):
        from gw_proxy import responses_to_chat, chat_to_responses_response, synthesize_responses_sse
        try:
            req_obj = json.loads(body)
        except Exception:
            self._write_json(400, {"error": {"message": "invalid responses request"}})
            return
        want_stream = bool(req_obj.get("stream"))
        chat_body = responses_to_chat(body)

        status, headers_list, raw, key_used = _try_upstream(
            chat_body, self.headers, _UP1[3] + "/v1/chat/completions"
        )

        if status != 200:
            self._write_json(status, {"error": {"message": raw.decode("utf-8", "replace")[:2000]}})
            return

        chat_obj = json.loads(raw)
        responses_resp = chat_to_responses_response(chat_obj)
        _chat_usage = chat_obj.get("usage") or {}
        if _chat_usage:
            _write_usage_sidecar("/v1/responses", req_obj.get("model", ""), _chat_usage, key_used)
        if want_stream:
            self._write_sse(synthesize_responses_sse(responses_resp))
        else:
            self._write_json(200, responses_resp)

    def _forward_response(self, status, headers_list, raw, req_path, req_model, key_used):
        """Forward a buffered response to the client."""
        content_type = ""
        for k, v in headers_list:
            if k.lower() == "content-type":
                content_type = v.lower()

        is_sse = "text/event-stream" in content_type

        # Scan for usage
        found_usage = None
        if is_sse:
            for line in raw.split(b"\n"):
                line = line.strip()
                if line.startswith(b"data: "):
                    data_part = line[6:]
                    if data_part.strip() and data_part.strip() != b"[DONE]":
                        try:
                            obj = json.loads(data_part)
                            u = obj.get("usage")
                            if isinstance(u, dict) and u:
                                found_usage = u
                        except Exception:
                            pass
        else:
            try:
                obj = json.loads(raw)
                u = obj.get("usage")
                if isinstance(u, dict) and u:
                    found_usage = u
            except Exception:
                pass

        if found_usage:
            _write_usage_sidecar(req_path, req_model, found_usage, key_used)

        # Send response
        self.send_response(status)
        for k, v in headers_list:
            if k.lower() in HOP_BY_HOP or k.lower() == "transfer-encoding":
                continue
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _write_json(self, status, obj):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _write_sse(self, data: bytes):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        self.wfile.write(f"{len(data):X}\r\n".encode() + data + b"\r\n0\r\n\r\n")

    def log_message(self, fmt, *args):
        pass

    do_GET = _proxy
    do_POST = _proxy
    do_PUT = _proxy
    do_DELETE = _proxy
    do_PATCH = _proxy
    do_HEAD = _proxy
    do_OPTIONS = _proxy


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    if not API_KEY_1:
        sys.stderr.write("gw_proxy_dual: GW_API_KEY not set; refusing to start\n")
        return 2
    if not API_KEY_2:
        sys.stderr.write("gw_proxy_dual: GW_API_KEY_2 not set; refusing to start\n")
        return 2
    sys.stderr.write(
        f"gw_proxy_dual listening on http://{LISTEN_HOST}:{LISTEN_PORT}\n"
        f"  key1 (primary):   {UPSTREAM_1}\n"
        f"  key2 (fallback):  {UPSTREAM_2}\n"
        f"  dual-429 wait:    {DUAL_WAIT}s\n"
    )
    srv = ThreadingServer((LISTEN_HOST, LISTEN_PORT), ProxyHandler)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
