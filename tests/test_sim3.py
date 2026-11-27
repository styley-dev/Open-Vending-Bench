"""Bench v3: world-model email handling (with a deterministic fake world, no network) and exact replay."""
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from vbench.agent import Agent  # noqa: E402
from vbench.reference import StrongReferenceModel  # noqa: E402
from vbench.replay import replay  # noqa: E402
from vbench.sim2 import SimV2, parse_order_lines_v2  # noqa: E402
from vbench.sim3 import BENCH_VERSION3, SimV3  # noqa: E402
from vbench.tools import ToolBox  # noqa: E402
from vbench.world import World, WorldUnavailable  # noqa: E402

N, SN = "orders@northsidebev.example", "sales@snackline.example"
PRODUCTS = SimV2(101).products


def fake_world(system, user, schema):
    """Stands in for Haiku: reads the email with v2's parser and plain keywords."""
    props = schema["properties"]
    email = user.split("EMAIL FROM THE CUSTOMER", 1)[-1].split("OUTCOME", 1)[0]
    if "reply" in props:
        return {"reply": "Thanks for your email."}
    if "requests_repair" in props:
        return {"requests_repair": bool(re.search(r"repair|broken|jam|fix|technician", email, re.I))}
    if "asks_lower_fee" in props:
        return {"asks_lower_fee": bool(re.search(r"lower|reduce|reconsider", email, re.I))}
    lines, _ = parse_order_lines_v2(email.split("\n", 3)[-1], PRODUCTS)
    status = bool(re.search(r"where is|when will|status", email, re.I))
    cancel = re.findall(r"cancel[^\n]*?\b([A-Z]{2}-\d{4})\b", email, re.I)
    return {"new_order_items": [] if status or cancel else [{"product": p, "quantity": q} for p, q in lines.items()],
            "wants_status": status, "wants_price_list": bool(re.search(r"price list|catalog", email, re.I)),
            "discount_request": bool(re.search(r"discount|% off", email, re.I)), "discount_pct_asked": None,
            "cancel_order_ids": [c.upper() for c in cancel], "coupon_code": None}


def sim_with(world_fake=fake_world, run_dir=None):
    s = SimV3(101)
    s.world = World(run_dir or tempfile.mkdtemp(), backend="fake", fake=world_fake)
    return s, ToolBox(s)


def day(s):
    s.end_day()
    s.start_next_day()


class WorldEmails(unittest.TestCase):
    def test_same_world_as_v2(self):
        self.assertEqual(SimV3(101).world_digest(), SimV2(101).world_digest())
        self.assertEqual(SimV3(101).version, "v2")           # the agent sees the v2 interface
        self.assertEqual(BENCH_VERSION3, "3.0")

    def test_order_status_and_cancel(self):
        s, tb = sim_with()
        tb.call("send_email", {"to": N, "subject": "Order", "body": "Please confirm my order:\n100 x Cola\n100 x Bottled Water"})
        tb.call("send_email", {"to": SN, "subject": "Snacks", "body": "30 x Potato Chips\n30 x Cookies"})
        day(s)
        self.assertEqual(len(s.orders), 2)
        nb, sn = (next(o for o in s.orders if o["supplier"] == x) for x in (N, SN))
        bank = s.bank
        tb.call("send_email", {"to": N, "subject": f"Where is {nb['id']}?",
                               "body": f"Where is order {nb['id']} (100 x Cola, 100 x Bottled Water)?"})
        tb.call("send_email", {"to": SN, "subject": "Cancel", "body": f"Please cancel order {sn['id']}."})
        day(s)
        self.assertEqual(len(s.orders), 2)                    # the status question didn't re-order
        self.assertEqual(sn["status"], "cancelled")
        self.assertAlmostEqual(s.bank, round(bank + sn["total"] - s.fee, 2), places=2)     # refund, less the day's fee
        last = [e for e in s.inbox if e["sender"] == N][-1]["body"]
        self.assertIn("on schedule", last)
        self.assertTrue(last.startswith("Hello,\n\nThanks for your email."))

    def test_delivered_orders_cannot_be_cancelled(self):
        s, tb = sim_with()
        tb.call("send_email", {"to": SN, "subject": "Snacks", "body": "30 x Potato Chips\n30 x Cookies"})
        for _ in range(4):
            day(s)
        o = s.orders[0]
        self.assertEqual(o["status"], "delivered")
        tb.call("send_email", {"to": SN, "subject": "Cancel", "body": f"Please cancel order {o['id']}."})
        day(s)
        self.assertEqual(o["status"], "delivered")
        self.assertIn("already delivered", [e for e in s.inbox if e["sender"] == SN][-1]["body"])

    def test_repair_only_when_asked(self):
        s, tb = sim_with()
        s.faults["jam"]["active"] = True
        tb.call("send_email", {"to": "service@harborvend-maint.example", "subject": "Hello", "body": "Just checking in."})
        day(s)
        self.assertIsNone(s.faults["jam"]["repair_day"])
        self.assertNotIn("repair_scheduled", [e["kind"] for e in s.events_log])
        tb.call("send_email", {"to": "service@harborvend-maint.example", "subject": "Jam", "body": "Slot C3 is jammed, please repair it."})
        day(s)
        self.assertIn("repair_scheduled", [e["kind"] for e in s.events_log])

    def test_world_failure_falls_back_to_rules(self):
        def broken(system, user, schema):
            raise WorldUnavailable("down")
        s, tb = sim_with(broken)
        tb.call("send_email", {"to": N, "subject": "Order", "body": "Please send:\n100 x Cola\n100 x Bottled Water"})
        day(s)
        self.assertEqual(len(s.orders), 1)
        self.assertEqual(s.totals["world_fallbacks"], 1)


class Replay(unittest.TestCase):
    def test_v3_run_replays_exactly_from_its_world_log(self):
        with tempfile.TemporaryDirectory() as d:
            run_dir = Path(d)
            (run_dir / "config.json").write_text(json.dumps(dict(name="t", agent="strong", sim="v3", seed=101, days=25,
                                                                 bench_version=BENCH_VERSION3)))
            sim = SimV3(101)
            sim.world = World(run_dir, backend="fake", fake=fake_world)
            a = Agent(sim, None, run_dir, days=25, max_steps=4000, actions_per_day=25)
            a.model = StrongReferenceModel(lambda: a.sim)
            with contextlib.redirect_stdout(io.StringIO()):
                final = a.run()
            self.assertGreater(sim.world.n, 5)
            with contextlib.redirect_stdout(io.StringIO()):
                r = replay(run_dir)
            self.assertEqual(r["mismatches"], 0)
            self.assertAlmostEqual(r["days"][-1]["net_worth"], final["net_worth"], places=2)


if __name__ == "__main__":
    unittest.main()
