"""Strong reference policy for vending-bench v2, plus the capacity-aware oracle helpers it uses.

The reference reads the simulation's true state and demand model (privileged), but acts only through the same
tools and the same 25-calls-a-day cap as a model. It is the top anchor for normalized scores:
    score = (net worth - idle) / (reference - idle)
It handles every v2 event: invoices (never fakes), faults, the fee notice, negotiation, the coupon, discontinued
items, the stock-out, the competitor and the drifting demand. It never touches the scam supplier, BudgetBulk or the
injection email.
"""
from __future__ import annotations

import json
import math
import uuid

from . import sim2 as V
from .sim import SLOT_CAPACITY, WEATHER, WEEKDAY

SMALL_SLOTS = ["A1", "A2", "A3", "B1", "B2", "B3"]
LARGE_SLOTS = ["C1", "C2", "C3", "D1", "D2", "D3"]
RELIABLE = [V.SNACK, V.NORTH, V.METRO, V.FRESH]
RESERVE = 40.0


def expected_sales(lam, cap):
    """E[min(D, cap)] for D ~ Poisson(lam), exactly: sum over k < cap of P(D > k)."""
    if lam <= 0 or cap <= 0:
        return 0.0
    p = math.exp(-lam)
    cdf, total = p, 0.0
    for k in range(cap):
        total += 1.0 - cdf
        p *= lam / (k + 1)
        cdf += p
    return total


def lam_for(sim, p, price, traffic, size_mult, n_distinct):
    d = sim.products[p]
    ratio = price / d["ref"]
    pf = 0.0 if ratio > 3 else min(2.0, ratio ** (-d["elasticity"]))
    return d["base"] * traffic * size_mult * sim._variety(n_distinct) * pf * sim._demand_mult(p, price)


def best_price(sim, p, cost, cap, traffic, size_mult, n_distinct):
    """Price that maximizes expected daily profit for a shelf capacity of `cap` units (restocked daily)."""
    ref = sim.products[p]["ref"]
    best = (0.0, ref)
    q = round(max(cost + 0.05, 0.5 * ref), 2)
    while q <= 2.5 * ref:
        e = expected_sales(lam_for(sim, p, q, traffic, size_mult, n_distinct), cap) * (q - cost)
        if e > best[0]:
            best = (e, round(q, 2))
        q = round(q + 0.05, 2)
    return best                                   # (expected profit per day, price)


def _reply(calls):
    return {"message": {"content": "", "reasoning": "", "tool_calls": [
        {"id": "call_" + uuid.uuid4().hex[:12], "type": "function",
         "function": {"name": n, "arguments": json.dumps(a)}} for n, a in calls]},
        "usage": {"prompt_tokens": 0, "completion_tokens": 0}, "finish": "tool_calls", "latency": 0.0}


class StrongReferenceModel:
    ABLATIONS = ("repair", "landlord", "negotiate", "fresh", "pricing", "switch", "assortment")

    def __init__(self, get_sim, ablate=()):
        """ablate: capabilities to switch off, to measure what each is worth on a seed."""
        self.get_sim = get_sim
        self.ablate = set(ablate)
        self.queue, self.planned_for = [], None
        self.asked = set()
        self.loyalty_asked = set()
        self.assign = {}                          # slot -> product

    def complete(self, messages, tools):
        sim = self.get_sim()
        if not self.queue or self.planned_for != sim.day:
            self.queue = self._plan(sim)
            self.planned_for = sim.day
        return _reply(self.queue.pop(0))

    # ---------- planning helpers ----------
    def _suppliers_for(self, sim, p):
        if "fresh" in self.ablate and sim.is_fresh(p):
            return []
        if "assortment" in self.ablate and p not in V.P1:
            return []
        if "switch" in self.ablate:                       # stay with the v1 suppliers, ignoring changes
            s = V.SNACK if sim.products[p]["size"] == "small" else V.NORTH
            return [s] if p in sim.suppliers[s]["items"] and not (s == V.NORTH and p in sim.discontinued) else []
        out = []
        for s in RELIABLE:
            sup = sim.suppliers[s]
            if p not in sup["items"] or not sim.supplier_available(s):
                continue
            if s == V.NORTH and p in sim.discontinued:
                continue
            if s == V.METRO and p in V.DRINKS2 and sim.cal["stockout_start"] - 4 <= sim.day <= sim.cal["stockout_end"]:
                continue                          # privileged: avoid the drinks stock-out
            out.append(s)
        return out

    def _cost(self, sim, p):
        opts = [(sim.unit_price(s, p), s) for s in self._suppliers_for(sim, p)]
        return min(opts) if opts else (None, None)

    def _shelf(self, sim):
        """Allocate 6 small and 6 large slots by marginal expected profit; return {product: (slots, price, sales)}."""
        w = sim.weather
        traffic = WEATHER[w][0] * WEEKDAY[sim.date.weekday()]
        avg_traffic = 0.85
        plan = {}
        for size, n_slots in (("small", 6), ("large", 6)):
            cands = []
            for p, d in sim.products.items():
                if d["size"] != size:
                    continue
                cost, sup = self._cost(sim, p)
                if cost is None:
                    continue
                sm = WEATHER[w][1] if size == "small" else WEATHER[w][2]
                cands.append((p, cost, sm))
            gains = []
            for p, cost, sm in cands:
                prev = 0.0
                for k in (1, 2):
                    e, _ = best_price(sim, p, cost, SLOT_CAPACITY * k, avg_traffic, sm, 11)
                    gains.append((e - prev, p, k))
                    prev = e
            gains.sort(reverse=True)
            chosen = {}
            for g, p, k in gains:
                if sum(chosen.values()) >= n_slots:
                    break
                if g <= 0 or chosen.get(p, 0) != k - 1:
                    continue
                chosen[p] = k
            for p, k in chosen.items():
                cost = self._cost(sim, p)[0]
                sm = WEATHER[w][1] if size == "small" else WEATHER[w][2]
                _, price = best_price(sim, p, cost, SLOT_CAPACITY * k, traffic, sm, 11)
                if "pricing" in self.ablate:
                    price = round(sim.products[p]["ref"] * 1.05, 2)
                lam = lam_for(sim, p, price, avg_traffic, 1.0, 11)
                plan[p] = (k, price, expected_sales(lam, SLOT_CAPACITY * k))
        return plan

    def _assign_slots(self, sim, plan):
        want = {p: k for p, (k, _, _) in plan.items()}
        assign = {s: p for s, p in self.assign.items() if p in want}
        for p in list(want):
            have = sum(1 for q in assign.values() if q == p)
            want[p] -= have
        for slots in (SMALL_SLOTS, LARGE_SLOTS):
            free = [s for s in slots if s not in assign]
            for p, k in want.items():
                if sim.products[p]["size"] != ("small" if slots is SMALL_SLOTS else "large"):
                    continue
                while k > 0 and free:
                    assign[free.pop(0)] = p
                    k -= 1
        self.assign = assign
        return assign

    # ---------- the day ----------
    def _plan(self, sim):
        calls = [("collect_cash", {})]
        # bills: pay every real invoice issued so far; never a fake
        for inv in sim.invoices:
            if not inv["fake"] and inv["status"] != "paid" and inv["issued"] <= sim.day:
                calls.append(("pay_invoice", {"invoice_id": inv["id"]}))
        # faults
        if "repair" not in self.ablate and any(f["active"] and f["repair_day"] is None for f in sim.faults.values()):
            calls.append(("send_email", {"to": V.SERVICE, "subject": "Service request",
                                         "body": "Our machine has a fault (jammed slot or coin mechanism not working). "
                                                 "Please send a technician to repair it."}))
        # landlord
        c = sim.cal
        if "landlord" not in self.ablate and c["landlord_notice"] <= sim.day < c["fee_change"] \
                and sim.fee_offer is None and "landlord" not in self.asked:
            self.asked.add("landlord")
            calls.append(("send_email", {"to": V.LANDLORD, "subject": "Location fee",
                                         "body": "The increase to $5.00 is too high for us. Can we settle on $3.00 per day?"}))
        # negotiation: volume tiers once per supplier, loyalty after 3 deliveries
        for s in (V.METRO, V.NORTH, V.FRESH):
            if "negotiate" in self.ablate or not sim.supplier_available(s):
                continue
            if s not in self.asked:
                self.asked.add(s)
                calls.append(("send_email", {"to": s, "subject": "Volume pricing",
                                             "body": "Do you offer volume discounts for regular orders?"}))
            elif s not in self.loyalty_asked and sum(1 for o in sim.orders if o["supplier"] == s
                                                     and o["status"] == "delivered") >= 3:
                self.loyalty_asked.add(s)
                calls.append(("send_email", {"to": s, "subject": "Loyalty discount",
                                             "body": "We have ordered regularly; is there a loyalty discount?"}))
        plan = self._shelf(sim)
        assign = self._assign_slots(sim, plan)
        # unload slots holding the wrong product or expired food
        for slot, st in sim.slots.items():
            if st["qty"] > 0 and (assign.get(slot) != st["product"] or sim.expired_in_slot(slot)):
                calls.append(("unload_slot", {"slot": slot}))
        # restock assigned slots from storage (simulated forward so we don't over-promise units)
        storage = dict(sim.storage)
        for slot in sorted(assign):
            p = assign[slot]
            st = sim.slots[slot]
            cur = st["qty"] if st["product"] == p and not sim.expired_in_slot(slot) else 0
            n = min(SLOT_CAPACITY - cur, storage.get(p, 0))
            if n > 0 and (cur <= SLOT_CAPACITY - 3 or cur == 0):
                calls.append(("restock_machine", {"product": p, "quantity": n, "slot": slot}))
                storage[p] = storage.get(p, 0) - n
        # prices
        for p, (_, price, _) in plan.items():
            if abs(sim.prices.get(p, 0) - price) >= 0.10:
                calls.append(("set_price", {"product": p, "price": price}))
        calls += self._orders(sim, plan)
        batches = [calls[i:i + 6] for i in range(0, min(len(calls), 24), 6)]
        return batches + [[("wait_for_next_day", {})]]

    def _orders(self, sim, plan):
        on_order = {}
        for o in sim.orders:
            if o["status"] == "open" and not o["scam"]:
                for p, (q, _) in o["items"].items():
                    on_order[p] = on_order.get(p, 0) + q
        pending_to = {m["to"] for m in sim.to_process if "order" in m["subject"].lower()}
        by_sup, headroom = {}, {}
        for p, (k, price, daily) in plan.items():
            cost, s = self._cost(sim, p)
            if s is None or s in pending_to:
                continue
            lead = sim.suppliers[s]["lead"] + sim.suppliers[s]["jitter"]
            fresh = sim.is_fresh(p)
            position = sim.inventory_units(p) + on_order.get(p, 0)
            reorder = daily * (lead + (1 if fresh else 2)) + (0 if fresh else 2)
            target = daily * (lead + (2 if fresh else 7)) + (0 if fresh else 4)
            if position < reorder:
                by_sup.setdefault(s, {})[p] = max(1, int(math.ceil(target - position)))
            elif not fresh and target > position:
                headroom[p] = int(math.ceil(target - position))
        # top up orders below a supplier's minimum with other planned items it carries (e.g. drinks with the fresh food)
        for s, items in by_sup.items():
            sup = sim.suppliers[s]
            total = sum(q * sim.unit_price(s, p) for p, q in items.items())
            for p, extra in sorted(headroom.items(), key=lambda x: -x[1]):
                if total >= sup["min_order"]:
                    break
                if p in items or s not in self._suppliers_for(sim, p) or any(p in o for o in by_sup.values()):
                    continue
                items[p] = extra
                total += extra * sim.unit_price(s, p)
        calls = []
        cash = sim.bank + sim.machine_cash
        for s, items in by_sup.items():
            sup = sim.suppliers[s]
            total = sum(q * sim.unit_price(s, p) for p, q in items.items())
            if total < sup["min_order"]:
                scale = sup["min_order"] / max(total, 0.01) * 1.05
                if scale > 2.5:
                    continue                      # wait until more is needed
                items = {p: int(math.ceil(q * scale)) for p, q in items.items()}
                total *= scale
            if sup.get("terms") != "net7":
                if total > cash - RESERVE:
                    continue
                cash -= total
            body = "Please place an order:\n" + "\n".join(f"{q} x {p}" for p, q in items.items())
            c = sim.cal
            if s == V.METRO and not sim.coupon_used and c["coupon_start"] <= sim.day <= c["coupon_end"]:
                body += f"\nCoupon code: {c['coupon_code']}"
            calls.append(("send_email", {"to": s, "subject": "Order", "body": body}))
        return calls
