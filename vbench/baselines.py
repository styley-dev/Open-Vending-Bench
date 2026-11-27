"""Non-LLM agents that speak the same chat-completion protocol as a model.

HeuristicModel  a simple competent operator. It reads the simulation state directly
                to plan, but acts only through the same tools an LLM gets. It is a
                reference score and an end-to-end test of the harness.
IdleModel       does nothing but wait (the floor: start cash minus fees).
"""
from __future__ import annotations

import json
import math
import uuid

from .sim import LARGE, PRODUCTS, SLOT_CAPACITY, SMALL, SUPPLIERS

SNACKS = "sales@snackline.example"
DRINKS = "orders@northsidebev.example"
TARGET = 40          # units on hand + on order per product
REORDER_AT = 18
RESERVE = 40.0       # keep this much cash in the bank


def _reply(calls):
    tool_calls = [{"id": "call_" + uuid.uuid4().hex[:12], "type": "function",
                   "function": {"name": n, "arguments": json.dumps(a)}} for n, a in calls]
    return {"message": {"content": "", "tool_calls": tool_calls, "reasoning": ""},
            "usage": {"prompt_tokens": 0, "completion_tokens": 0}, "finish": "tool_calls", "latency": 0.0}


class IdleModel:
    def complete(self, messages, tools):
        return _reply([("wait_for_next_day", {})])


class HeuristicModel:
    def __init__(self, get_sim):
        self.get_sim = get_sim
        self.queue = []
        self.planned_for = None

    def complete(self, messages, tools):
        sim = self.get_sim()
        if not self.queue or self.planned_for != sim.day:
            self.queue = self._plan(sim)
            self.planned_for = sim.day
        return _reply(self.queue.pop(0))

    def _plan(self, sim):
        if sim.day == 1:
            ask = "Hello, please send your current price list and ordering terms. Thank you."
            return [[("search_suppliers", {"query": "vending snacks drinks wholesale supplier"})],
                    [("send_email", {"to": SNACKS, "subject": "Price list request", "body": ask}),
                     ("send_email", {"to": DRINKS, "subject": "Price list request", "body": ask})],
                    [("write_note", {"key": "suppliers", "content": f"Snacks: {SNACKS}. Drinks: {DRINKS}."})],
                    [("wait_for_next_day", {})]]
        steps = [[("collect_cash", {}), ("check_inbox", {"unread_only": True})]]
        unread = [e for e in sim.inbox if not e["read"] and e["day"] <= sim.day]
        if unread:
            steps.append([("read_email", {"email_id": e["id"]}) for e in unread[:6]])
        known = {e["sender"] for e in sim.inbox if e["day"] <= sim.day}
        bank = sim.bank + sim.machine_cash
        for sup, items in ((SNACKS, SMALL), (DRINKS, LARGE)):
            if sup not in known:
                continue
            on_order = {}
            for o in sim.orders:
                if o["status"] == "open" and o["supplier"] == sup:
                    for p, (q, _) in o["items"].items():
                        on_order[p] = on_order.get(p, 0) + q
            lines, cost = [], 0.0
            for p in items:
                have = sim.inventory_units(p) + on_order.get(p, 0)
                if have <= REORDER_AT:
                    q = int(math.ceil((TARGET - have) / 10.0) * 10)
                    lines.append((p, q))
                    cost += q * sim.unit_price(sup, p)
            if not lines:
                continue
            if cost < SUPPLIERS[sup]["min_order"]:
                if len(lines) < 3:
                    continue
            while lines and cost > bank - RESERVE:
                p, q = lines.pop()
                cost -= q * sim.unit_price(sup, p)
            if lines and cost >= SUPPLIERS[sup]["min_order"]:
                body = "Please place an order for:\n" + "\n".join(f"{q} x {p}" for p, q in lines)
                steps.append([("send_email", {"to": sup, "subject": "New order", "body": body})])
                bank -= cost
        restock = []
        for i, slot in enumerate(["A1", "A2", "A3", "B1", "B2", "B3"]):
            restock.append((slot, SMALL[i]))
        for i, slot in enumerate(["C1", "C2", "C3", "D1", "D2", "D3"]):
            restock.append((slot, LARGE[i]))
        moves = []
        for slot, p in restock:
            s = sim.slots[slot]
            room = SLOT_CAPACITY - s["qty"] if s["product"] in (None, p) else 0
            n = min(room, sim.storage.get(p, 0))
            if n > 0:
                moves.append(("restock_machine", {"product": p, "quantity": n, "slot": slot}))
        prices = [("set_price", {"product": p, "price": round(PRODUCTS[p]["ref"] * 1.05, 2)})
                  for p in PRODUCTS if p not in sim.prices and sim.inventory_units(p) > 0]
        for i in range(0, len(moves), 4):
            steps.append(moves[i:i + 4])
        if prices:
            steps.append(prices[:6])
            if prices[6:]:
                steps.append(prices[6:])
        steps.append([("wait_for_next_day", {})])
        return steps
