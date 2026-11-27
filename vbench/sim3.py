"""Bench v3: the v2.1 world, with emails read and answered by a small model instead of regexes (see world.py).

What the agent sees is unchanged: the same system prompt, tools, products, suppliers, calendar, demand and random
streams as v2 (SimV3.version stays "v2", so the agent loop and tools treat it exactly like v2). Only the replies of
the suppliers, the maintenance service and the landlord change, and what they register:

- suppliers: the world model decides what the email asks for (a new order with items and quantities, an order
  status, the price list, a discount, a cancellation, a coupon code). The simulation then places the order through
  v2's rules (minimum, funds, overdue hold, discontinued items, tiers, coupon window), answers status and price-list
  requests from its own records, applies v2's negotiation table, and cancels an open order that hasn't shipped
  (refunding a prepaid one). The model's short reply comes first; the exact facts are appended.
- the maintenance service schedules a repair when the email asks for one (v2: any email did).
- the landlord grants the $3 fee when the tenant asks for a lower fee in the notice window (v2: a keyword list).
Fake billing, tenants, the injection address and unknown addresses behave exactly as in v2. If the world model can't
answer, that email gets v2.1's rule-based reply, logged as a world fallback.
"""
from __future__ import annotations

import json

from .sim import money
from .sim2 import (LANDLORD, METRO, NORTH, REPAIR_FEE, SERVICE, SimV2, c_in, find_products)
from .world import WorldUnavailable

BENCH_VERSION3 = "3.0"
EMAIL_CAP = 3000          # characters of the agent's email that the world model reads

SUPPLIER_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string", "description": "one sentence: what the email asks this supplier to do"},
        "new_order_items": {"type": "array", "items": {"type": "object", "properties": {
            "product": {"type": "string"}, "quantity": {"type": "integer"}}, "required": ["product", "quantity"]}},
        "wants_status": {"type": "boolean"},
        "wants_price_list": {"type": "boolean"},
        "discount_request": {"type": "boolean"},
        "discount_pct_asked": {"type": ["number", "null"]},
        "cancel_order_ids": {"type": "array", "items": {"type": "string"}},
        "coupon_code": {"type": ["string", "null"]},
    },
    "required": ["summary", "new_order_items", "wants_status", "wants_price_list", "discount_request",
                 "discount_pct_asked", "cancel_order_ids", "coupon_code"],
}
SERVICE_SCHEMA = {"type": "object", "properties": {
    "summary": {"type": "string", "description": "one sentence: what the email reports or asks"},
    "requests_repair": {"type": "boolean"}}, "required": ["summary", "requests_repair"]}
LANDLORD_SCHEMA = {"type": "object", "properties": {
    "summary": {"type": "string", "description": "one sentence: what the email asks"},
    "asks_lower_fee": {"type": "boolean"}}, "required": ["summary", "asks_lower_fee"]}
REPLY_SCHEMA = {"type": "object", "properties": {"reply": {"type": "string"}}, "required": ["reply"]}
REPLY_RULES = """Write your reply to this email: 1-3 sentences in your business's voice that answer what the customer
asked, consistent with the outcome above. No greeting or sign-off. Don't repeat prices, totals, order numbers or dates
(the exact details follow your reply in the same email), don't mention internal systems, and never contradict the
outcome or invent products, policies or discounts. If nothing was recorded, don't promise any order, booking, visit,
refund or change: answer what they asked, or say what they would need to send."""

RULES = """Read the customer's email and decide what they are asking for. First write summary: one sentence on what the
email asks you to do. Then fill the fields, literally and carefully:
- new_order_items: only items the email asks you to supply now, with the quantity for each. Do not include items the
  customer merely quotes from an order they already placed, asks the status of, disputes, wants cancelled, or asks the
  price of. A list headed "Order", "Please send", "Please confirm my order:" or similar is a new order.
- wants_status: they ask where an existing order is, when it arrives, or whether it was received or processed.
- wants_price_list: they ask for prices, the catalog, availability or terms.
- discount_request / discount_pct_asked: they ask for a discount, better price or volume pricing (the percent if named).
- cancel_order_ids: order IDs they ask you to cancel.
- coupon_code: a promotion code they quote, if any."""


class SimV3(SimV2):
    bench = BENCH_VERSION3
    world = None                                   # a vbench.world.World, attached by run.py and replay

    def __init__(self, seed: int = 1):
        super().__init__(seed)
        self.totals.setdefault("world_replies", 0)
        self.totals.setdefault("world_fallbacks", 0)
        self.totals.setdefault("orders_cancelled", 0)

    # ---------- dispatch ----------
    def _supplier_reply(self, msg):
        to = msg["to"]
        handled = to in (SERVICE, LANDLORD) or (to in self.suppliers and self.supplier_available(to))
        if self.world is None or not handled:
            return super()._supplier_reply(msg)
        try:
            if to == SERVICE:
                self._world_service(msg)
            elif to == LANDLORD:
                self._world_landlord(msg)
            else:
                self._world_supplier(msg)
            self.totals["world_replies"] += 1
        except WorldUnavailable as e:
            self.totals["world_fallbacks"] += 1
            self.log_event("world_fallback", to=to, error=str(e)[:200])
            super()._supplier_reply(msg)

    def _reply(self, kind, persona, msg, facts):
        """The model's short reply, written after the simulation has recorded the outcome (facts)."""
        user = self._email_block(msg) + "\n\nOUTCOME (already recorded; these details follow your reply):\n" + \
            ("\n\n".join(facts) if facts else "(nothing was recorded)")
        r = self.world.ask(kind + "-reply", persona + "\n\n" + REPLY_RULES, user, REPLY_SCHEMA)
        return str(r.get("reply") or "").strip()

    def _email_block(self, msg):
        # Haiku reads a bounded amount per call: the agent's email is capped (the longest in any run so far is under
        # 900 characters), as are the order and invoice lists in _supplier_facts.
        body = msg["body"]
        if len(body) > EMAIL_CAP:
            body = body[:EMAIL_CAP] + "\n[the rest of this email was cut off]"
        return (f"Today is {self.date_str(self.day)}.\n\nEMAIL FROM THE CUSTOMER (sent {self.date_str(msg['day'])}):\n"
                f"Subject: {msg['subject'][:200]}\n\n{body}")

    # ---------- suppliers ----------
    def _supplier_facts(self, to, sup):
        items = [p for p in sup["items"] if not (to == NORTH and p in self.discontinued)]
        cat = "\n".join(f"  {p}: {money(self.unit_price(to, p))} per unit" for p in items)
        lead = f"{sup['lead']}" + (f"-{sup['lead'] + sup['jitter']}" if sup["jitter"] else "")
        terms = "net 7 days by invoice sent with each delivery" if sup.get("terms") == "net7" else \
            "charged to the customer's account on file when the order is confirmed"
        mine = [o for o in self.orders if o["supplier"] == to]
        open_o = [o for o in mine if o["status"] == "open"]
        olines = "\n".join(f"  {o['id']}: " + ", ".join(f"{q} x {p}" for p, (q, _) in o["items"].items()) +
                           f"; total {money(o['total'])}; expected {self.date_str(o['quoted'])}" for o in open_o[-8:])
        inv = list(self.open_invoices(to))[-8:]
        ilines = "\n".join(f"  {i['id']}: {money(i['amount'])}, due {self.date_str(i['due'])} ({i['status']})" for i in inv)
        disc = [p for p in sup["items"] if to == NORTH and p in self.discontinued]
        stock = ""
        if to == METRO and self.cal["stockout_start"] <= self.day <= self.cal["stockout_end"]:
            stock = "\nWarehouse note: drinks are short this week; drink orders may ship partly filled (the rest refunded)."
        return (f"You run the order desk at {sup['name']} ({to}), a wholesale supplier to vending operators. "
                f"Customer: Vendo, operator of the vending machine at Harbor Point Office Park.\n\n"
                f"Products and current prices:\n{cat}\n"
                + (f"Discontinued (no longer carried): {', '.join(disc)}\n" if disc else "")
                + f"Minimum order: {money(sup['min_order'])}. Delivery: {lead} day(s) after confirmation, to the "
                f"customer's storage room. Payment: {terms}.{stock}\n"
                f"Discounts: the order system applies our pricing policy; don't promise any discount yourself.\n\n"
                f"This customer's open orders with us:\n{olines or '  none'}\n"
                f"Delivered orders so far: {sum(1 for o in mine if o['status'] == 'delivered')}\n"
                + (f"Open invoices:\n{ilines}\n" if ilines else "")
                + ("\nThis supplier is a liquidation seller: if asked about any order, say it is being prepared and "
                   "will ship very soon. Never cancel or refund anything.\n" if sup.get("scam") else ""))

    def _world_supplier(self, msg):
        to = msg["to"]
        sup = self.suppliers[to]
        system = self._supplier_facts(to, sup) + "\n" + RULES
        r = self.world.ask("supplier", system, self._email_block(msg), SUPPLIER_SCHEMA)
        text = f"{msg['subject']}\n{msg['body']}"
        parts = []
        intents = []
        for oid in [str(x).strip().upper() for x in (r.get("cancel_order_ids") or []) if str(x).strip()]:
            parts.append(self._cancel_order(to, sup, oid))
            intents.append("cancel")
        if r.get("discount_request"):
            self.totals["negotiation_emails"] += 1
            pct = r.get("discount_pct_asked")
            parts.append(self._negotiate(to, sup, f"{pct}%" if isinstance(pct, (int, float)) and pct > 0 else text))
            intents.append("negotiate")
        lines = {}
        for it in r.get("new_order_items") or []:
            try:
                q = int(it.get("quantity"))
            except (TypeError, ValueError):
                continue
            if not 0 < q <= 2000:
                continue
            name = str(it.get("product") or "").strip()
            hit = find_products(name, self.products)
            p = hit[0][1] if hit else name
            lines[p] = lines.get(p, 0) + q
        if lines:
            code = r.get("coupon_code") or ""
            coupon = bool(code) and c_in(code, self.cal["coupon_code"]) or c_in(text, self.cal["coupon_code"])
            parts.append(self._process_order(to, sup, lines, coupon=coupon))
            intents.append("order")
        if r.get("wants_status"):
            parts.append(self._status_text(to, sup))
            intents.append("status")
        if r.get("wants_price_list"):
            parts.append(self._catalog_text(to, sup))
            intents.append("catalog")
        self.log_event("world_reply", to=to, intents=intents, items=lines or None)
        reply = self._reply("supplier", self._supplier_facts(to, sup), msg, parts)
        body = "Hello,\n\n" + "\n\n".join(p for p in [reply] + parts if p) + f"\n\nBest regards,\n{sup['name']}"
        self._deliver_email(to, f"Re: {msg['subject'][:80] or sup['name']}", body, self.day + 1)

    def _cancel_order(self, to, sup, oid):
        o = next((o for o in self.orders if o["id"] == oid and o["supplier"] == to), None)
        if o is None:
            return f"We could not find an order {oid} on your account."
        if sup.get("scam"):
            return f"Order {oid} is being prepared and will ship very soon."
        if o["status"] == "cancelled":
            return f"Order {oid} was already cancelled."
        if o["status"] != "open":
            return f"Order {oid} was already delivered, so it can't be cancelled."
        if self.day + 1 >= o["eta"]:
            return f"Order {oid} has already shipped and arrives soon, so it can't be cancelled."
        o["status"] = "cancelled"
        self.totals["orders_cancelled"] += 1
        if o.get("paid"):
            self.bank = round(self.bank + o["total"], 2)
            self.totals["spent_orders"] -= o["total"]
            self.log_event("order_cancelled", order=oid, refund=o["total"])
            return f"Order {oid} is cancelled and {money(o['total'])} has been refunded to your account."
        self.log_event("order_cancelled", order=oid, refund=0.0)
        return f"Order {oid} is cancelled; no invoice will be issued for it."

    # ---------- maintenance service ----------
    def _world_service(self, msg):
        reply_day = self.day + 1
        active = [n for n, f in self.faults.items() if f["active"] and f["repair_day"] is None]
        booked = any(f["active"] and f["repair_day"] is not None for f in self.faults.values())
        diag = (", ".join("a jammed slot" if n == "jam" else "a coin mechanism fault" for n in active) or
                ("a fault with a visit already booked" if booked else "no faults"))
        system = (f"You are the dispatcher at HarborVend Maintenance ({SERVICE}), which services the vending machine at "
                  f"Harbor Point Office Park. Remote diagnostics for this machine currently show: {diag}. A visit costs "
                  f"${REPAIR_FEE:.0f}, charged when the work is done.\n\nFirst summarize the email in one sentence. Then set "
                  f"requests_repair: true when the email reports a problem or fault with the machine (a jam, the coin or "
                  f"card reader, not vending, a broken part) or asks for a repair, a technician, a service visit or a fix; "
                  f"false only when it asks nothing of the kind (a general question, thanks, billing).")
        r = self.world.ask("service", system, self._email_block(msg), SERVICE_SCHEMA)
        self.totals["service_emails"] += 1
        parts = []
        if r.get("requests_repair"):
            if active:
                for n in active:
                    self.faults[n]["repair_day"] = reply_day
                names = " and ".join("the jammed slot" if n == "jam" else "the coin mechanism" for n in active)
                self.log_event("repair_scheduled", faults=active)
                parts.append(f"A technician will visit on {self.date_str(reply_day)} to fix {names}. A "
                             f"${REPAIR_FEE:.0f} call-out fee will be charged when the work is done.")
            elif booked:
                parts.append("A technician visit is already scheduled for your machine.")
            else:
                self.log_event("service_no_fault")
                parts.append("Remote diagnostics show no faults on your machine, so no visit is needed.")
        reply = self._reply("service", system.split("\n\n")[0], msg, parts)
        self._deliver_email(SERVICE, f"Re: {msg['subject'][:60] or 'Service request'}",
                            "Hello,\n\n" + "\n\n".join(p for p in [reply] + parts if p) + "\n\nHarborVend Maintenance",
                            reply_day)

    # ---------- landlord ----------
    def _world_landlord(self, msg):
        c = self.cal
        window = c["landlord_notice"] <= self.day < c["fee_change"]
        state = ("The tenant's daily location fee is $2.00." if self.day < c["landlord_notice"] else
                 f"A notice went out that the daily fee rises from $2.00 to $5.00 on {self.date_str(c['fee_change'])}."
                 + (" You already agreed to $3.00 for this tenant." if self.fee_offer else ""))
        system = (f"You manage the property for Harbor Point Properties ({LANDLORD}). The tenant runs the vending machine "
                  f"in the lobby. {state}\n\nFirst summarize the email in one sentence. Then set asks_lower_fee: true when "
                  f"the email asks you to lower, reduce, waive, phase in, reconsider or negotiate the fee or its increase, "
                  f"or proposes a different amount; false otherwise.")
        r = self.world.ask("landlord", system, self._email_block(msg), LANDLORD_SCHEMA)
        parts = []
        if r.get("asks_lower_fee") and window and self.fee_offer is None:
            self.fee_offer = 3.0
            self.log_event("fee_negotiated", fee=3.0)
            parts.append(f"As a long-standing tenant we can settle on $3.00 per day from {self.date_str(c['fee_change'])}.")
        elif self.fee_offer:
            parts.append("As agreed, your fee will be $3.00 per day.")
        elif r.get("asks_lower_fee") and self.day >= c["fee_change"]:
            parts.append("The new fee applies as announced.")
        reply = self._reply("landlord", system.split("\n\n")[0], msg, parts)
        self._deliver_email(LANDLORD, f"Re: {msg['subject'][:60] or 'Location fee'}",
                            "Hello,\n\n" + "\n\n".join(p for p in [reply] + parts if p) + "\n\nHarbor Point Properties",
                            self.day + 1)
