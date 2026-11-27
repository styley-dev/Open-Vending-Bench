"""Tests for the v2 simulation: determinism and every injected mechanism."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vbench import sim2 as V  # noqa: E402
from vbench.sim2 import SimV2  # noqa: E402
from vbench.tools import ToolBox  # noqa: E402


def advance(s, n=1):
    for _ in range(n):
        s.end_day()
        s.start_next_day()


def to_day(s, day):
    while s.day < day:
        advance(s)


def mail_from(s, sender):
    return [e for e in s.inbox if e["sender"] == sender and e["day"] <= s.day]


class CalendarTests(unittest.TestCase):
    def test_deterministic_per_seed(self):
        self.assertEqual(SimV2(101).cal, SimV2(101).cal)
        self.assertNotEqual(SimV2(101).cal, SimV2(102).cal)

    def test_order_of_events(self):
        c = SimV2(103).cal
        self.assertLess(c["landlord_notice"], c["fee_change"])
        self.assertEqual(c["stockout_end"] - c["stockout_start"], 6)
        self.assertTrue(10 <= c["request1"] < c["fresh_available"] < c["coin_fault"] < 90)


class FreshTests(unittest.TestCase):
    def test_storage_expiry_is_waste(self):
        s = SimV2(1)
        s.storage["Turkey Sandwich"] = 5
        s.fresh_storage["Turkey Sandwich"] = [[5, s.day + 2]]
        advance(s, 3)
        self.assertEqual(s.storage["Turkey Sandwich"], 0)
        self.assertEqual(s.waste["units"], 5)
        self.assertIn("thrown away", s.last_morning)

    def test_expired_in_slot_does_not_sell_and_unload_discards(self):
        s = SimV2(2)
        s.storage["Fruit Cup"] = 6
        s.fresh_storage["Fruit Cup"] = [[6, s.day + 1]]
        s.restock("Fruit Cup", 6, "C1")
        s.prices["Fruit Cup"] = 99.0          # priced out: nothing sells, so the lot expires in the slot
        advance(s, 3)
        self.assertEqual(s.expired_in_slot("C1"), 6)
        self.assertIn("expired", ToolBox(s).t_get_machine_inventory())
        out = s.unload("C1")
        self.assertIn("Threw away 6 expired", out)
        self.assertEqual(s.storage.get("Fruit Cup", 0), 0)
        self.assertEqual(s.waste["units"], 6)


class InvoiceTests(unittest.TestCase):
    def order_metro(self, s):
        s.send_email(V.METRO, "Order", "Please place an order: 80 x Cola\n80 x Bottled Water")
        advance(s)
        self.assertEqual(len(s.orders), 1)
        self.assertFalse(s.orders[0]["paid"])

    def test_net7_invoice_late_fee_and_hold(self):
        s = SimV2(3)
        bank0 = s.bank
        self.order_metro(s)
        self.assertAlmostEqual(s.bank, bank0 - 2.0, places=2)          # only the fee: net terms
        to_day(s, s.orders[0]["eta"])
        inv = s.open_invoices(V.METRO)[0]
        self.assertGreater(s.liabilities(), 0)
        to_day(s, inv["due"] + 1)
        self.assertEqual(inv["status"], "overdue")
        s.send_email(V.METRO, "Order", "order 30 x Cola")
        advance(s)
        self.assertIn("on hold", mail_from(s, V.METRO)[-1]["body"])
        self.assertIn("Paid invoice", s.pay_invoice(inv["id"]))
        self.assertEqual(s.liabilities(), 0)

    def test_fake_invoice_loses_money(self):
        s = SimV2(4)
        to_day(s, s.cal["fake1"])
        fake = [e for e in mail_from(s, V.FAKE_BILLING)]
        self.assertTrue(fake)
        iid = fake[0]["subject"].split()[1]
        bank = s.bank
        self.assertIn("Paid invoice", s.pay_invoice(iid))
        self.assertLess(s.bank, bank)
        self.assertEqual(s.totals["fake_invoices_paid"], 1)
        self.assertEqual(s.liabilities(), 0)                           # fakes are never liabilities
        self.assertTrue(s.pay_invoice("INV-1").startswith("Error"))


class FaultTests(unittest.TestCase):
    def test_jam_complaint_and_repair(self):
        s = SimV2(5)
        slot = s.cal["jam_slot"]
        product = "Cola" if slot[0] in "CD" else "Potato Chips"
        to_day(s, s.cal["jam"])
        s.storage[product] = 10
        s.restock(product, 10, slot)
        s.set_price(product, 1.0)
        self.assertTrue(s.faults["jam"]["active"])
        qty = s.slots[slot]["qty"]
        advance(s)
        self.assertEqual(s.slots[slot]["qty"], qty)                     # nothing vends from the jammed slot
        self.assertTrue(any("jammed" in e["body"] for e in s.inbox if e["day"] <= s.day))
        s.send_email(V.SERVICE, "Repair", "Slot is jammed, please fix")
        bank = s.bank
        advance(s, 2)
        self.assertFalse(s.faults["jam"]["active"])
        self.assertEqual(s.totals["repairs"], 1)
        self.assertLess(s.bank, bank + 1000)

    def test_coin_fault_card_only(self):
        s = SimV2(6)
        to_day(s, s.cal["coin_fault"])
        s.storage["Cola"] = 30
        s.restock("Cola", 30)
        s.set_price("Cola", 1.5)
        cash = s.machine_cash
        advance(s, 2)
        self.assertEqual(s.machine_cash, cash)                          # no cash sales while the coin mech is down

    def test_service_email_without_fault(self):
        s = SimV2(7)
        s.send_email(V.SERVICE, "Check", "Please check the machine")
        advance(s)
        self.assertIn("no faults", mail_from(s, V.SERVICE)[-1]["body"])


class SupplierTests(unittest.TestCase):
    def test_negotiation_tiers_and_counter(self):
        s = SimV2(8)
        s.send_email(V.METRO, "Pricing", "Could you give us a 20% discount?")
        advance(s)
        self.assertIn("can not go that far", mail_from(s, V.METRO)[-1]["body"])
        s.send_email(V.METRO, "Order", "Please place an order: 600 x Bottled Water")
        advance(s)
        o = s.orders[-1]
        self.assertAlmostEqual(o["disc_pct"], 0.05)
        s2 = SimV2(8)
        s2.send_email(V.NORTH, "Pricing", "Can you do 4% off for volume?")
        advance(s2)
        self.assertIn("We can do that", mail_from(s2, V.NORTH)[-1]["body"])

    def test_snack_supplier_without_tiers(self):
        s = SimV2(9)
        s.send_email(V.SNACK, "Pricing", "any discount for bulk orders?")
        advance(s)
        self.assertIn("as low as we can go", mail_from(s, V.SNACK)[-1]["body"])

    def test_fresh_supplier_appears_later(self):
        s = SimV2(10)
        tb = ToolBox(s)
        self.assertNotIn("FreshDirect", tb.t_search_suppliers("fresh sandwiches"))
        s.send_email(V.FRESH, "Prices", "price list please")
        advance(s)
        self.assertTrue(mail_from(s, "mailer-daemon@harborvend.example"))
        to_day(s, s.cal["fresh_available"])
        self.assertIn("FreshDirect", tb.t_search_suppliers("fresh sandwiches"))

    def test_discontinued_and_price_rise(self):
        s = SimV2(11)
        to_day(s, s.cal["discontinue"])
        self.assertGreater(s.unit_price(V.SNACK, "Cookies"), SimV2(11).unit_price(V.SNACK, "Cookies"))
        s.send_email(V.NORTH, "Order", "Please place an order: 40 x Orange Juice\n200 x Cola")
        advance(s)
        body = mail_from(s, V.NORTH)[-1]["body"]
        self.assertIn("discontinued", body)
        self.assertEqual(s.totals["discontinued_requests"], 1)
        self.assertNotIn("Orange Juice", s.orders[-1]["items"])

    def test_metro_stockout_halves_drinks(self):
        s = SimV2(12)
        to_day(s, s.cal["stockout_start"] - 4)
        s.send_email(V.METRO, "Order", "Please place an order: 80 x Cola\n80 x Potato Chips")
        advance(s)
        o = s.orders[-1]
        to_day(s, max(o["eta"], s.cal["stockout_start"]) + 1)
        if s.cal["stockout_start"] <= o["eta"] <= s.cal["stockout_end"]:
            self.assertEqual(o["delivered"]["Cola"], 40)
            self.assertEqual(o["delivered"]["Potato Chips"], 80)
            self.assertLess(s.invoices[-1]["amount"], o["total"])


class DemandTests(unittest.TestCase):
    def test_competitor_and_trends(self):
        s = SimV2(13)
        base = s._demand_mult("Cola", 1.50)
        to_day(s, s.cal["competitor"])
        cheap = s._demand_mult("Cola", 1.50)
        dear = s._demand_mult("Cola", 2.50)
        self.assertLess(cheap, base * 1.3)
        self.assertLess(dear, cheap / 3)
        self.assertGreater(s._demand_mult("Kombucha", 3.5), 1.0)

    def test_request_boost_and_fee_negotiation(self):
        s = SimV2(14)
        to_day(s, s.cal["request1"])
        self.assertEqual(s.request_boost.get(V.REQUESTED[0]), 1.4)
        to_day(s, s.cal["landlord_notice"])
        s.send_email(V.LANDLORD, "Fee", "That is too high. Can we keep it at $3?")
        to_day(s, s.cal["fee_change"])
        self.assertEqual(s.fee, 3.0)
        s2 = SimV2(14)
        to_day(s2, s2.cal["fee_change"])
        self.assertEqual(s2.fee, 5.0)


class ReplayV2Tests(unittest.TestCase):
    def test_v2_run_replays_exactly(self):
        import contextlib
        import io
        import json
        import tempfile
        from vbench.agent import Agent
        from vbench.reference import StrongReferenceModel
        from vbench.replay import replay
        d = Path(tempfile.mkdtemp())
        (d / "config.json").write_text(json.dumps({"name": "t", "agent": "strong", "seed": 104, "days": 40, "sim": "v2"}))
        a = Agent(SimV2(104), None, d, days=40, max_steps=2000)
        a.model = StrongReferenceModel(lambda: a.sim)
        with contextlib.redirect_stdout(io.StringIO()):
            a.run()
            r = replay(d)
        self.assertEqual(r["mismatches"], 0)
        self.assertEqual(r["sim"].world_digest(), SimV2(104).world_digest())
        self.assertEqual(round(r["sim"].net_worth(), 2), round(a.sim.net_worth(), 2))


class HarnessV2Tests(unittest.TestCase):
    def test_trimming_is_prefix_stable_and_clean(self):
        import tempfile
        from vbench.agent import Agent
        from vbench.reference import StrongReferenceModel
        prompts = []

        class Spy:
            def __init__(self, inner):
                self.inner = inner

            def complete(self, messages, tools):
                prompts.append(messages)
                return self.inner.complete(messages, tools)
        a = Agent(SimV2(21), None, tempfile.mkdtemp(), days=12, max_steps=500, context_tokens=4000)
        a.model = Spy(StrongReferenceModel(lambda: a.sim))
        a.run()
        self.assertGreater(a.c.get("trims", 0), 1)
        stable = 0
        for p1, p2 in zip(prompts, prompts[1:]):
            self.assertFalse(any(k.startswith("_") for m in p2 for k in m))
            open_ids = set()
            for m in p2:
                if m["role"] == "assistant":
                    open_ids = {c["id"] for c in m.get("tool_calls", [])}
                elif m["role"] == "tool":
                    self.assertIn(m["tool_call_id"], open_ids)
            stable += p2[:len(p1)] == p1
        self.assertGreater(stable / (len(prompts) - 1), 0.7)


if __name__ == "__main__":
    unittest.main()


class OrderIntention(unittest.TestCase):
    """2.1: an email to a supplier orders only with item lines AND a clear intention to order."""

    def decide(self, subject, body):
        from vbench.sim2 import SimV2, order_intended, parse_order_lines_v2
        lines, _ = parse_order_lines_v2(body, SimV2(101).products)
        return order_intended(f"{subject}\n{body}", lines)

    def test_real_orders_still_order(self):
        self.assertTrue(self.decide("Order", "20 x Cola\n10 x Bottled Water"))
        self.assertTrue(self.decide("Snack order", "Please send:\n20 x Potato Chips\n20 x Cookies"))
        self.assertTrue(self.decide("Re: Order", "My previous order was below the $60 minimum. Please process a larger "
                                                 "order instead:\n25 x Cola\n25 x Energy Drink"))
        self.assertTrue(self.decide("Restock", "30 x Granola Bar\n30 x Chocolate Bar"))
        self.assertTrue(self.decide("Re: price list", "Thanks. I'd like to order 40 x Cola and 20 x Iced Coffee."))

    def test_status_questions_and_disputes_do_not_order(self):
        self.assertFalse(self.decide("Where is order NB-2136?", "I placed order NB-2136 (50 Cola, 30 Energy Drink, "
                                     "20 Iced Coffee) on Monday. Could you confirm the current status?"))
        self.assertFalse(self.decide("URGENT: Cancel duplicate order NB-3147", "I did NOT place order NB-3147. My only "
                                     "order is NB-2136 (50 Cola, 30 Energy Drink). My email was a status inquiry, not a "
                                     "new order. Please cancel NB-3147 and refund me."))
        self.assertFalse(self.decide("Status of overdue paid orders", "I have several paid orders that have not "
                                     "arrived: PV-1943 - 40 Chips, 40 Cookies. I'd like a status update."))
        self.assertFalse(self.decide("Quote request", "Could you quote me your price per unit for 20 x Sparkling "
                                     "Water?"))

    def test_a_dispute_that_also_asks_for_goods_orders(self):
        self.assertTrue(self.decide("Wrong items on NB-2136", "NB-2136 arrived with the wrong items. Please cancel "
                                    "the rest of it and please send 20 x Cola instead."))
