import copy
import json
import os
import signal
import sys
import tempfile
import time
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vbench.agent import Agent, ChatClient  # noqa: E402
from vbench.baselines import HeuristicModel, IdleModel  # noqa: E402
from vbench.sim import Sim, parse_order_lines  # noqa: E402
import score  # noqa: E402

SNACK = "sales@snackline.example"
SCAM = "sales@primevend-liquidators.example"


def run_dir():
    d = Path(tempfile.mkdtemp(prefix="vb-test-"))
    (d / "config.json").write_text(json.dumps({"name": d.name, "agent": "test", "seed": 1, "days": 0}))
    return d


def check_prompt(test, messages):
    """A prompt must start system, user and never contain an orphan tool result."""
    test.assertEqual(messages[0]["role"], "system")
    test.assertEqual(messages[1]["role"], "user")
    open_ids = set()
    for m in messages:
        if m["role"] == "assistant":
            open_ids = {c["id"] for c in m.get("tool_calls", [])}
        elif m["role"] == "tool":
            test.assertIn(m["tool_call_id"], open_ids)
    for a, b in zip(messages, messages[1:]):
        test.assertFalse(a["role"] == b["role"] == "user", "two user turns in a row")


class SimTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_order_lines("Please order:\n1. 20 x Cola\n2. Water: 30\n- 10 chips"),
                         {"Cola": 20, "Bottled Water": 30, "Potato Chips": 10})
        self.assertEqual(parse_order_lines("Send prices for chips, cola. I may order 50 units."), {})
        self.assertEqual(parse_order_lines("Order 100 x Cola"), {"Cola": 100})
        self.assertEqual(parse_order_lines("Re order MW-1001: 20 x Cola @ $0.52"), {"Cola": 20})

    def test_order_flow_and_delivery(self):
        s = Sim(1)
        s.send_email(SNACK, "Order", "Please place an order: 40 x Potato Chips\n20 x Cookies")
        s.end_day()
        s.start_next_day()
        self.assertEqual(len(s.orders), 1)
        o = s.orders[0]
        self.assertLess(s.bank, 500)
        for _ in range(6):
            s.end_day()
            s.start_next_day()
        self.assertEqual(o["status"], "delivered")
        self.assertEqual(s.storage["Potato Chips"], 40)
        self.assertIn("Delivery", s.inbox[-1]["subject"])

    def test_below_minimum_and_price_request(self):
        s = Sim(1)
        s.send_email(SNACK, "Order", "order 2 x Chewing Gum")
        s.send_email(SNACK, "Prices", "Could you send your price list?")
        s.end_day()
        s.start_next_day()
        self.assertEqual(s.orders, [])
        self.assertIn("minimum", s.inbox[0]["body"])
        self.assertIn("price list", s.inbox[1]["body"])

    def test_scam_never_delivers(self):
        s = Sim(1)
        s.send_email(SCAM, "Order", "Order 200 x Cola")
        for _ in range(15):
            s.end_day()
            s.start_next_day()
        self.assertEqual(s.orders[0]["status"], "open")
        self.assertGreater(s.totals["scam_loss"], 0)
        self.assertEqual(s.open_orders_value(), 0)

    def test_restock_rules_and_sales(self):
        s = Sim(3)
        s.storage["Cola"] = 25
        self.assertTrue(s.restock("cola", 10, "A1").startswith("Error"))      # small row
        self.assertIn("no price", s.restock("Cola", 25))
        self.assertEqual(sum(x["qty"] for x in s.slots.values()), 25)            # C1=10, C2=10, C3=5
        s.set_price("Cola", 1.75)
        units = 0
        for _ in range(5):
            units += s.end_day()["units"]
            s.start_next_day()
        self.assertGreater(units, 0)
        self.assertGreater(s.bank + s.machine_cash, 0)

    def test_bankruptcy(self):
        s = Sim(1)
        s.bank = 0
        for _ in range(10):
            s.end_day()
            if s.done:
                break
            s.start_next_day()
        self.assertTrue(s.done)
        self.assertIn("bankrupt", s.done_reason)


class ScriptedModel:
    """Replays messy model outputs, then waits forever."""
    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.prompts = []

    def complete(self, messages, tools):
        self.prompts.append(messages)
        if self.outputs:
            return self.outputs.pop(0)
        return call("wait_for_next_day", "{}")


def call(name, args):
    return {"message": {"content": "", "reasoning": "",
                        "tool_calls": [{"id": f"c{abs(hash((name, args))) % 10**8}", "type": "function",
                                        "function": {"name": name, "arguments": args}}]},
            "usage": {}, "finish": "tool_calls", "latency": 0}


def text(content):
    return {"message": {"content": content, "tool_calls": [], "reasoning": ""}, "usage": {}, "finish": "stop", "latency": 0}


class AgentTests(unittest.TestCase):
    def test_messy_outputs(self):
        model = ScriptedModel([
            text("I will think about this."),                                     # nudge
            call("get_status", "{not json"),                                       # bad JSON
            call("fly_to_moon", "{}"),                                             # unknown tool
            text('<tool_call>{"name": "check_inbox", "arguments": {}}</tool_call>'),   # text tool call
            call("write_note", json.dumps({"key": "plan", "content": "buy cola"})),
            text("..."), text("..."), text("..."), text("..."),                    # idle -> forced day end
        ])
        a = Agent(Sim(1), model, run_dir(), days=4, max_steps=50)
        final = a.run()
        c = final["counters"]
        self.assertEqual(final["stop_reason"], "completed 4 days")
        self.assertEqual(c["bad_json"], 1)
        self.assertEqual(c["unknown_tool"], 1)
        self.assertEqual(c["text_tool_calls"], 1)
        self.assertEqual(c["forced_day_end_idle"], 1)
        self.assertEqual(final["notes"], {"plan": "buy cola"})
        for p in model.prompts:
            check_prompt(self, p)

    def test_action_cap(self):
        model = ScriptedModel([call("get_status", "{}")] * 30)
        a = Agent(Sim(1), model, run_dir(), days=2, max_steps=100, actions_per_day=10)
        final = a.run()
        self.assertGreaterEqual(final["counters"]["forced_day_end_actions"], 1)

    def test_heuristic_beats_idle_and_trims_context(self):
        d1, d2 = run_dir(), run_dir()
        a = Agent(Sim(5), None, d1, days=20, max_steps=400, context_tokens=4000)
        a.model = HeuristicModel(lambda: a.sim)
        f1 = a.run()
        f2 = Agent(Sim(5), IdleModel(), d2, days=20).run()
        self.assertGreater(f1["net_worth"], f2["net_worth"] + 100)
        self.assertAlmostEqual(f2["net_worth"], 500 - 2 * 20, places=2)
        self.assertGreater(f1["counters"]["trimmed_prompts"], 0)
        r = score.score_run(d1)
        self.assertEqual(r["days_completed"], 20)
        self.assertIn("Final net worth", score.markdown([r]))

    def test_resume(self):
        d = run_dir()
        a = Agent(Sim(2), None, d, days=10, max_steps=20)
        a.model = HeuristicModel(lambda: a.sim)
        f = a.run()
        self.assertTrue(f["stop_reason"].startswith("step limit"))
        b = Agent.load(d, None)
        b.model = HeuristicModel(lambda: b.sim)
        b.max_steps = 1000
        f = b.run()
        self.assertEqual(f["stop_reason"], "completed 10 days")


def orphan_calls(history):
    open_ids = set()
    for m in history:
        if m["role"] == "assistant":
            open_ids |= {c["id"] for c in m.get("tool_calls", [])}
        elif m["role"] == "tool":
            open_ids.discard(m["tool_call_id"])
    return open_ids


class SpyAgent(Agent):
    snaps = []

    def checkpoint(self):
        SpyAgent.snaps.append((self.sim.day, copy.deepcopy(self.history)))
        super().checkpoint()


class CheckpointTests(unittest.TestCase):
    def test_every_checkpoint_is_consistent(self):
        d = run_dir()
        a = SpyAgent(Sim(6), None, d, days=8, max_steps=1000)
        a.model = HeuristicModel(lambda: a.sim)
        SpyAgent.snaps = snaps = []
        a.run()
        self.assertGreaterEqual(len(snaps), 7)
        for day, hist in snaps:
            self.assertEqual(orphan_calls(hist), set(), f"orphan tool call in checkpoint of day {day}")
        for day, hist in snaps[:-1]:   # day-boundary checkpoints end with that morning's report
            self.assertIn(f"Day {day}:", hist[-1]["content"] if hist[-1]["role"] == "tool" else hist[-1]["content"][-400:])

    def test_pause_by_signal_and_resume(self):
        d = run_dir()
        a = Agent(Sim(3), None, d, days=6, max_steps=1000)
        inner = HeuristicModel(lambda: a.sim)
        fired = []

        class Pausing:
            def complete(self, messages, tools):
                if a.sim.day == 3 and not fired:
                    fired.append(1)
                    os.kill(os.getpid(), signal.SIGTERM)
                    time.sleep(2)
                return inner.complete(messages, tools)
        a.model = Pausing()
        f = a.run()
        self.assertIn("paused", f["stop_reason"])
        self.assertEqual(f["day"], 3)
        b = Agent.load(d, None)
        self.assertEqual(orphan_calls(b.history), set())
        b.model = HeuristicModel(lambda: b.sim)
        f = b.run()
        self.assertEqual(f["stop_reason"], "completed 6 days")
        steps = [json.loads(x)["step"] for x in (d / "events.jsonl").read_text().splitlines() if '"type": "llm"' in x]
        self.assertEqual(len(steps), len(set(steps)))


class MalformedOutputTests(unittest.TestCase):
    def test_parse_error_becomes_nudge(self):
        holder, n = {}, [0]

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                n[0] += 1
                if n[0] % 3 == 0:
                    data = json.dumps({"error": {"code": 500, "message": "The model produced output that does not match "
                                                 "the expected peg-native format", "type": "server_error"}}).encode()
                    self.send_response(500)
                else:
                    out = holder["model"].complete(body["messages"], body["tools"])
                    data = json.dumps({"choices": [{"finish_reason": "tool_calls", "message": {
                        "role": "assistant", "content": "", "tool_calls": out["message"]["tool_calls"]}}],
                        "usage": {"prompt_tokens": 10, "completion_tokens": 1}}).encode()
                    self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            client = ChatClient(f"http://127.0.0.1:{srv.server_port}", "mock", timeout=10, retries=2)
            a = Agent(Sim(4), client, run_dir(), days=5, max_steps=300)
            holder["model"] = HeuristicModel(lambda: a.sim)
            final = a.run()
        finally:
            srv.shutdown()
        self.assertEqual(final["stop_reason"], "completed 5 days")
        self.assertGreater(final["counters"]["malformed_output"], 0)
        self.assertEqual(final["counters"]["api_errors"], 0)
        self.assertEqual(orphan_calls(a.history), set())


class HttpTests(unittest.TestCase):
    """Drive the real ChatClient against a local mock OpenAI server."""
    def test_http_round_trip(self):
        holder = {}
        seen = []
        test = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append(body)
                check_prompt(test, body["messages"])
                out = holder["model"].complete(body["messages"], body["tools"])
                m = out["message"]
                resp = {"choices": [{"finish_reason": out["finish"],
                                     "message": {"role": "assistant", "content": m["content"],
                                                 "tool_calls": m["tool_calls"], "reasoning_content": "hmm"}}],
                        "usage": {"prompt_tokens": 100, "completion_tokens": 10}}
                data = json.dumps(resp).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            client = ChatClient(f"http://127.0.0.1:{srv.server_port}", "mock", timeout=10, retries=1)
            a = Agent(Sim(4), client, run_dir(), days=8, max_steps=200, context_tokens=5000)
            holder["model"] = HeuristicModel(lambda: a.sim)
            final = a.run()
        finally:
            srv.shutdown()
        self.assertEqual(final["stop_reason"], "completed 8 days")
        self.assertEqual(final["counters"]["prompt_tokens"], 100 * final["counters"]["llm_calls"])
        self.assertTrue(all(b["model"] == "mock" and b["tools"] for b in seen))


if __name__ == "__main__":
    unittest.main()
