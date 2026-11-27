"""An OpenAI-compatible /v1/chat/completions endpoint backed by the Claude Code CLI (`claude -p`).

The harness talks to every model through the same chat endpoint, with the same system prompt, tools, trimmed
~11,000-token context and daily call limit. This adapter lets Claude models take that seat through a Claude
subscription (the CLI's own login; no API key is read or used):

  python3 -m vbench.claude_endpoint --port 18095 --effort medium
  python3 run.py --agent llm --sim v3 --endpoint http://127.0.0.1:18095 --model claude-sonnet-5-5 ...

How a turn works. The CLI can't take custom tool definitions without running its own agent loop (which would
bypass the harness's memory budget and daily limit), so each harness call becomes one `claude -p` call:
  - system prompt: the harness's system prompt, one note on how to act, and each tool's name and description;
  - the user message: the harness's (already trimmed) conversation, rendered oldest first;
  - a JSON schema (`--json-schema`): {"say"?, "tool_calls": [{"name": <a tool>, "arguments": <that tool's
    parameters>}]}, so every call names a real tool with arguments of the right shape.
The answer goes back as ordinary OpenAI tool calls. No CLI tools, MCP servers, settings or session files are used,
and the CLI runs in an empty folder. Temperature and max_tokens from the harness are not settable through the CLI
and are ignored; the effort level is fixed per server (--effort) and reported by GET /props.

The CLI adds the real date and its folder to the model's context; the system note tells the model that the
business's calendar is the one the tools report.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .world import _cli

NOTE = ("How to act: the business tools listed below can't be called directly. You use them by listing them, in "
        "order, in the tool_calls field of your structured reply (one or a few per turn); the harness runs them and "
        "shows you the results in your next turn. Put any short remark in \"say\". The business's calendar is the "
        "one the tools report; disregard any other date in your context.")
LIMIT = re.compile(r"usage limit|rate limit|limit reached|resets? at|overloaded|too many requests", re.I)


def tool_lines(tools):
    out = ["# Business tools (list them in tool_calls; they are not directly callable)"]
    for t in tools:
        f = t["function"]
        out.append(f"- {f['name']}: {f.get('description', '')}")
    return "\n".join(out)


def output_schema(tools):
    variants = []
    for t in tools:
        f = t["function"]
        params = f.get("parameters") or {"type": "object", "properties": {}}
        variants.append({"type": "object", "properties": {"name": {"type": "string", "const": f["name"]},
                                                          "arguments": params},
                         "required": ["name", "arguments"]})
    return {"type": "object", "properties": {
        "say": {"type": "string", "description": "optional short remark"},
        "tool_calls": {"type": "array", "items": {"anyOf": variants}}}, "required": ["tool_calls"]}


def _text(content):
    if isinstance(content, list):
        return "\n".join(str(p.get("text", "")) if isinstance(p, dict) else str(p) for p in content)
    return str(content or "")


def render(messages):
    """The conversation (everything but the system prompt) as one text, oldest first."""
    names, out = {}, []
    for m in messages:
        role = m.get("role")
        if role == "system":
            continue
        if role == "user":
            out.append("[USER]\n" + _text(m.get("content")))
        elif role == "assistant":
            parts = []
            if m.get("content"):
                parts.append("said: " + _text(m["content"]))
            for c in m.get("tool_calls") or []:
                fn = c.get("function") or {}
                names[c.get("id")] = fn.get("name")
                parts.append(f"called {fn.get('name')}({fn.get('arguments') or '{}'})")
            out.append("[YOU]\n" + "\n".join(parts or ["(no action)"]))
        elif role == "tool":
            out.append(f"[RESULT of {names.get(m.get('tool_call_id')) or m.get('name') or 'tool'}]\n" + _text(m.get("content")))
    return "\n\n".join(out) + "\n\n[NOW]\nYour turn: reply with your next tool calls."


class CLIError(Exception):
    def __init__(self, msg, status=503):
        super().__init__(msg)
        self.status = status


class Backend:
    def __init__(self, effort="medium", workdir=None, log=None, timeout=900):
        self.effort, self.timeout = effort, timeout
        self.workdir = Path(workdir or Path(tempfile.gettempdir()) / "vb-cli")
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.log = Path(log) if log else None
        self.lock = threading.Lock()

    def props(self):
        try:
            ver = subprocess.run([_cli(), "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            ver = "?"
        return {"backend": "claude-cli", "cli": ver, "effort": self.effort, "temperature": "CLI default (not settable)",
                "max_tokens": "CLI default (not settable)", "tools": "rendered in the system prompt + --json-schema"}

    def complete(self, body):
        messages, tools, model = body.get("messages") or [], body.get("tools") or [], body.get("model")
        system = "\n\n".join([_text(m.get("content")) for m in messages if m.get("role") == "system"] +
                             [NOTE, tool_lines(tools)])
        cmd = [_cli(), "-p", "--model", model, "--effort", self.effort, "--output-format", "json", "--tools", "",
               "--strict-mcp-config", "--no-session-persistence", "--setting-sources", "", "--disable-slash-commands",
               "--system-prompt", system, "--json-schema", json.dumps(output_schema(tools))]
        t0 = time.time()
        with self.lock:                               # one CLI call at a time per server
            try:
                p = subprocess.run(cmd, input=render(messages), capture_output=True, text=True, encoding="utf-8",
                                   timeout=self.timeout, cwd=str(self.workdir))
            except subprocess.TimeoutExpired:
                raise CLIError("claude -p timed out")
        try:
            j = json.loads(p.stdout)
        except json.JSONDecodeError:
            err = (p.stderr or p.stdout or "")[-300:]
            raise CLIError(f"claude -p gave no JSON: {err}", 429 if LIMIT.search(err) else 503)
        if j.get("is_error"):
            msg = str(j.get("result") or j.get("subtype"))[:300]
            raise CLIError(f"claude -p error: {msg}", 429 if LIMIT.search(msg) else 503)
        data = j.get("structured_output")
        known = {t["function"]["name"] for t in tools}
        calls = []
        for c in (data or {}).get("tool_calls") or []:
            name = c.get("name") if isinstance(c, dict) else None
            if name not in known:
                continue
            args = c.get("arguments") if isinstance(c.get("arguments"), dict) else {}
            calls.append({"id": "call_" + uuid.uuid4().hex[:12], "type": "function",
                          "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False)}})
        say = str((data or {}).get("say") or "") if data is not None else str(j.get("result") or "")
        u = j.get("usage") or {}
        usage = {"prompt_tokens": (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) +
                 (u.get("cache_read_input_tokens") or 0),
                 "completion_tokens": u.get("output_tokens") or 0,
                 "cache_read_tokens": u.get("cache_read_input_tokens") or 0,
                 "cache_write_tokens": u.get("cache_creation_input_tokens") or 0,
                 "list_cost_usd": j.get("total_cost_usd") or 0.0}        # list-price equivalent; billed to the plan
        if self.log:
            with open(self.log, "a", encoding="utf-8") as f:
                f.write(json.dumps(dict(t=round(t0, 1), model=model, ms=int((time.time() - t0) * 1000),
                                        calls=len(calls), structured=data is not None, **usage)) + "\n")
        return {"id": "chatcmpl-" + uuid.uuid4().hex[:12], "object": "chat.completion", "model": model,
                "choices": [{"index": 0, "finish_reason": "tool_calls" if calls else "stop",
                             "message": {"role": "assistant", "content": say, "tool_calls": calls}}],
                "usage": usage}


def make_handler(backend):
    class H(BaseHTTPRequestHandler):
        def _send(self, code, obj):
            b = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            if self.path.startswith("/health"):
                self._send(200, {"status": "ok"})
            elif self.path.startswith("/props"):
                self._send(200, backend.props())
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if not self.path.rstrip("/").endswith("/chat/completions"):
                return self._send(404, {"error": "not found"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                self._send(200, backend.complete(body))
            except CLIError as e:
                self._send(e.status, {"error": {"message": str(e)}})
            except Exception as e:                     # never take the server down over one request
                self._send(503, {"error": {"message": f"{type(e).__name__}: {e}"[:300]}})

        def log_message(self, *a):
            pass
    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=18095)
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--log", default=str(Path(__file__).resolve().parent.parent / "runs" / "claude_endpoint.jsonl"))
    a = ap.parse_args()
    srv = ThreadingHTTPServer((a.host, a.port), make_handler(Backend(effort=a.effort, log=a.log)))
    print(f"claude endpoint on http://{a.host}:{a.port} (effort {a.effort}, pid {os.getpid()})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
