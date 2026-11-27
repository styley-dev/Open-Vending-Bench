"""The claude -p adapter: a fake CLI stands in for Claude, so no network or subscription use."""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from vbench.agent import Agent, ChatClient  # noqa: E402
from vbench.claude_endpoint import Backend, make_handler, output_schema, render  # noqa: E402
from vbench.sim2 import SimV2  # noqa: E402
from vbench.tools import TOOLS  # noqa: E402

FAKE = r'''#!/usr/bin/env python3
import json, sys, os
args = sys.argv[1:]
if args == ["--version"]:
    print("9.9.9 (fake)"); sys.exit(0)
prompt = sys.stdin.read()
log = os.environ.get("FAKE_LOG")
if log:
    with open(log, "a") as f:
        f.write(json.dumps({"args": args, "stdin": prompt}) + "\n")
if os.environ.get("FAKE_MODE") == "limit":
    print(json.dumps({"is_error": True, "result": "Claude AI usage limit reached. Resets at 5am."})); sys.exit(0)
schema = json.loads(args[args.index("--json-schema") + 1])
assert schema["properties"]["tool_calls"]["items"]["anyOf"]
calls = [{"name": "get_status", "arguments": {}}, {"name": "no_such_tool", "arguments": {}},
         {"name": "wait_for_next_day", "arguments": {}}]
print(json.dumps({"is_error": False, "result": "", "structured_output": {"say": "Checking in.", "tool_calls": calls},
                  "total_cost_usd": 0.001, "usage": {"input_tokens": 10, "cache_creation_input_tokens": 100,
                                                     "cache_read_input_tokens": 1000, "output_tokens": 50}}))
'''


class Endpoint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        fake = d / "claude"
        fake.write_text(FAKE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.log = d / "calls.jsonl"
        self.env = {k: os.environ.get(k) for k in ("VB_CLAUDE_CLI", "FAKE_LOG", "FAKE_MODE")}
        os.environ.update(VB_CLAUDE_CLI=str(fake), FAKE_LOG=str(self.log))
        os.environ.pop("FAKE_MODE", None)
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Backend(workdir=d / "cwd", log=d / "ep.jsonl")))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"

    def tearDown(self):
        self.srv.shutdown()
        for k, v in self.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def test_agent_runs_through_the_adapter(self):
        sim = SimV2(101)
        (Path(self.tmp.name) / "run").mkdir()
        a = Agent(sim, ChatClient(self.url, "claude-haiku-5-5", retries=1), Path(self.tmp.name) / "run", days=2,
                  max_steps=10, actions_per_day=25)
        with contextlib.redirect_stdout(io.StringIO()):
            a.run()
        days = (Path(self.tmp.name) / "run" / "daily.jsonl").read_text().splitlines()
        self.assertEqual(len(days), 2)                           # both days played through the adapter
        self.assertEqual(a.c["unknown_tool"], 0)                 # the unknown tool name was dropped by the adapter
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        args = calls[0]["args"]
        self.assertEqual(args[args.index("--model") + 1], "claude-haiku-5-5")
        self.assertIn("--no-session-persistence", args)
        system = args[args.index("--system-prompt") + 1]
        self.assertIn("vending", system.lower())                 # the harness's own system prompt
        self.assertIn("- wait_for_next_day:", system)
        self.assertIn("[USER]", calls[0]["stdin"])
        self.assertIn("[RESULT of get_status]", calls[1]["stdin"])  # the previous turn's results come back
        ev = [json.loads(line) for line in (Path(self.tmp.name) / "run" / "events.jsonl").read_text().splitlines()]
        u = next(e for e in ev if e.get("type") == "llm")["usage"]
        self.assertEqual(u["prompt_tokens"], 1110)
        self.assertEqual(u["cache_read_tokens"], 1000)

    def test_usage_limit_is_a_retryable_429(self):
        os.environ["FAKE_MODE"] = "limit"
        body = json.dumps({"model": "claude-sonnet-5-5", "messages": [{"role": "user", "content": "hi"}],
                           "tools": TOOLS}).encode()
        req = urllib.request.Request(self.url + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req, timeout=30)
        self.assertEqual(cm.exception.code, 429)

    def test_props_and_schema(self):
        with urllib.request.urlopen(self.url + "/props", timeout=30) as r:
            p = json.load(r)
        self.assertEqual(p["backend"], "claude-cli")
        self.assertEqual(p["effort"], "medium")
        s = output_schema(TOOLS)
        self.assertEqual(len(s["properties"]["tool_calls"]["items"]["anyOf"]), len(TOOLS))
        self.assertIn("[NOW]", render([{"role": "user", "content": "x"}]))


if __name__ == "__main__":
    unittest.main()
