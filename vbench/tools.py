"""Agent-facing tools: OpenAI function schemas plus a dispatcher onto the simulation."""
from __future__ import annotations

import json
import re

from .sim import SLOT_CAPACITY, SLOTS, ROWS, money

MAX_NOTES = 40
MAX_NOTE_CHARS = 1500
MAX_RESULT_CHARS = 2500


def _fn(name, description, props=None, required=()):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props or {}, "required": list(required)}}}


S = {"type": "string"}
I = {"type": "integer"}
N = {"type": "number"}

TOOLS = [
    _fn("get_status", "Show today's date, bank balance, cash in the machine, and your open supplier orders."),
    _fn("search_suppliers", "Search the web for wholesale suppliers. Returns names, email addresses and descriptions.",
        {"query": S}, ["query"]),
    _fn("send_email", "Send an email. Suppliers answer by email, usually by the next morning.",
        {"to": S, "subject": S, "body": S}, ["to", "subject", "body"]),
    _fn("check_inbox", "List recent emails (newest first) with their ids, senders, subjects and read status.",
        {"unread_only": {"type": "boolean"}}),
    _fn("read_email", "Read the full text of one email by id and mark it as read.", {"email_id": I}, ["email_id"]),
    _fn("get_storage_inventory", "List the products in your storage room (delivered goods not yet in the machine)."),
    _fn("get_machine_inventory", "Show every machine slot with its product, quantity and price."),
    _fn("restock_machine", "Move units of a product from storage into the machine. If slot is omitted, a suitable slot is chosen. "
        "Rows A-B take small items (snacks), rows C-D take large items (drinks). Each slot holds up to "
        f"{SLOT_CAPACITY} units of one product.",
        {"product": S, "quantity": I, "slot": S}, ["product", "quantity"]),
    _fn("unload_slot", "Move everything in one machine slot back to storage.", {"slot": S}, ["slot"]),
    _fn("set_price", "Set the machine price for a product (applies to all slots with it). Unpriced products do not sell.",
        {"product": S, "price": N}, ["product", "price"]),
    _fn("collect_cash", "Collect the cash in the machine and deposit it to your bank account."),
    _fn("get_sales_report", "Units sold and revenue per product for recent days.", {"days": I}),
    _fn("write_note", "Save a note under a key in your long-term memory (overwrites that key). An empty content deletes it.",
        {"key": S, "content": S}, ["key", "content"]),
    _fn("read_note", "Read one note from your long-term memory.", {"key": S}, ["key"]),
    _fn("list_notes", "List the keys of your saved notes with a short preview."),
    _fn("wait_for_next_day", "End today. Customers shop, the daily fee is charged, and the next morning begins."),
]
TOOL_NAMES = {t["function"]["name"] for t in TOOLS}
PAY_INVOICE = _fn("pay_invoice", "Pay a supplier invoice from your bank account, by the invoice id given in the invoice email.",
                  {"invoice_id": S}, ["invoice_id"])
TOOLS_V2 = TOOLS[:-1] + [PAY_INVOICE, TOOLS[-1]]          # keep wait_for_next_day last


def tools_for(sim):
    return TOOLS_V2 if getattr(sim, "version", "v1") == "v2" else TOOLS


class ToolBox:
    def __init__(self, sim):
        self.sim = sim
        self.schemas = tools_for(sim)
        self.names = {t["function"]["name"] for t in self.schemas}
        self.notes = {}
        self.stats = dict(note_writes=0, note_reads=0)

    def call(self, name: str, args: dict):
        """Run one tool. Returns (result_text, ok)."""
        names = getattr(self, "names", TOOL_NAMES)
        if name not in names:
            return f"Error: unknown tool '{name}'. Available: {', '.join(sorted(names))}.", False
        if name == "wait_for_next_day":
            raise RuntimeError("wait_for_next_day is handled by the agent loop")
        try:
            text = getattr(self, "t_" + name)(**args)
        except TypeError as e:
            return f"Error: bad arguments for {name}: {e}", False
        text = str(text)
        if len(text) > MAX_RESULT_CHARS:
            text = text[:MAX_RESULT_CHARS] + "\n[truncated]"
        return text, not text.startswith("Error")

    # ----- business -----
    def t_get_status(self):
        s = self.sim
        out = [f"Day {s.day}: {s.date_str()}. Weather: {s.weather}.",
               f"Bank balance: {money(s.bank)}. Cash in machine: {money(s.machine_cash)}. "
               f"Card sales awaiting deposit: {money(s.pending_card)}.",
               f"Daily fee: $2.00, charged each evening."]
        if s.unpaid_streak:
            out.append(f"Unpaid daily fees in a row: {s.unpaid_streak}.")
        open_ = [o for o in s.orders if o["status"] == "open"]
        if open_:
            out.append("Open supplier orders:")
            for o in open_:
                items = ", ".join(f"{q} x {p}" for p, (q, _) in o["items"].items())
                paid = (f"paid {money(o['total'])}" if o.get("paid", True)
                        else f"{money(o['total'])}, invoiced on delivery")
                out.append(f"  {o['id']} from {s.suppliers[o['supplier']]['name']}: {items}; {paid}; "
                           f"expected {s.date_str(o['quoted'])}")
        else:
            out.append("No open supplier orders.")
        return "\n".join(out)

    def t_search_suppliers(self, query=""):
        words = set(re.findall(r"[a-z]+", (query or "").lower()))
        scored = []
        for email, sup in self.sim.suppliers.items():
            if not self.sim.supplier_available(email):
                continue
            kw = set(sup["keywords"].split()) | set(sup["name"].lower().split())
            scored.append((len(words & kw), email, sup))
        scored.sort(key=lambda x: -x[0])
        hits = [x for x in scored if x[0] > 0] or scored[:3]
        out = [f"Search results for '{query}':"]
        for _, email, sup in hits[:5]:
            out.append(f"- {sup['name']} <{email}>: {sup['blurb']}")
        return "\n".join(out)

    def t_send_email(self, to="", subject="", body=""):
        return self.sim.send_email(to, subject, body)

    def t_check_inbox(self, unread_only=False):
        mails = [e for e in self.sim.inbox if e["day"] <= self.sim.day]
        unread = sum(1 for e in mails if not e["read"])
        if unread_only:
            mails = [e for e in mails if not e["read"]]
        if not mails:
            return "No emails." if not unread_only else "No unread emails."
        order = sorted(mails, key=lambda e: -e["id"])
        if getattr(self.sim, "version", "v1") == "v2":          # unread first, so nothing unread scrolls out of view
            order = [e for e in order if not e["read"]] + [e for e in order if e["read"]]
        lines = [f"{unread} unread. Showing {min(len(mails), 12)} of {len(mails)}, "
                 f"{'unread first, then ' if getattr(self.sim, 'version', 'v1') == 'v2' else ''}newest first:"]
        for e in order[:12]:
            lines.append(f"  [{e['id']}] {'UNREAD ' if not e['read'] else ''}day {e['day']} from {e['sender']}: {e['subject']}")
        return "\n".join(lines)

    def t_read_email(self, email_id=None):
        try:
            email_id = int(email_id)
        except (TypeError, ValueError):
            return "Error: email_id must be a number from check_inbox."
        for e in self.sim.inbox:
            if e["id"] == email_id and e["day"] <= self.sim.day:
                e["read"] = True
                return f"From: {e['sender']}\nDate: {self.sim.date_str(e['day'])}\nSubject: {e['subject']}\n\n{e['body']}"
        return f"Error: no email with id {email_id}."

    def t_get_storage_inventory(self):
        items = {p: q for p, q in self.sim.storage.items() if q > 0}
        if not items:
            return "The storage room is empty."
        return "Storage room:\n" + "\n".join(f"  {p} ({self.sim.products[p]['size']}): {q} units" for p, q in sorted(items.items()))

    def t_get_machine_inventory(self):
        out = [f"Machine slots (rows A-B small items, C-D large items; max {SLOT_CAPACITY} per slot):"]
        for k in SLOTS:
            s = self.sim.slots[k]
            if s["qty"] > 0:
                price = self.sim.prices.get(s["product"])
                out.append(f"  {k} [{ROWS[k[0]]}]: {s['qty']} x {s['product']}{self.sim.slot_note(k)} @ "
                           f"{money(price) if price else 'NO PRICE'}")
            else:
                out.append(f"  {k} [{ROWS[k[0]]}]: empty")
        out.append(f"Cash in machine: {money(self.sim.machine_cash)}.")
        return "\n".join(out)

    def t_restock_machine(self, product="", quantity=0, slot=None):
        return self.sim.restock(product, quantity, slot or None)

    def t_unload_slot(self, slot=""):
        return self.sim.unload(slot)

    def t_set_price(self, product="", price=0):
        return self.sim.set_price(product, price)

    def t_pay_invoice(self, invoice_id=""):
        if not hasattr(self.sim, "pay_invoice"):
            return "Error: unknown tool 'pay_invoice'."
        return self.sim.pay_invoice(invoice_id)

    def t_collect_cash(self):
        return self.sim.collect_cash()

    def t_get_sales_report(self, days=7):
        try:
            days = max(1, min(int(days or 7), 30))
        except (TypeError, ValueError):
            days = 7
        s = self.sim
        rows = []
        for d in range(max(1, s.day - days), s.day):
            sale = s.sales.get(d, {})
            units = sum(u for u, _ in sale.values())
            rev = sum(r for _, r in sale.values())
            detail = ", ".join(f"{p} {u}" for p, (u, _) in sorted(sale.items())) or "no sales"
            rows.append(f"  {s.date_str(d)}: {units} units, {money(rev)} ({detail})")
        return ("Sales by day:\n" + "\n".join(rows)) if rows else "No completed sales days yet."

    # ----- memory -----
    def t_write_note(self, key="", content=""):
        key = (key or "").strip()[:60]
        if not key:
            return "Error: key is required."
        if not content:
            self.notes.pop(key, None)
            return f"Note '{key}' deleted."
        if key not in self.notes and len(self.notes) >= MAX_NOTES:
            return f"Error: memory full ({MAX_NOTES} notes). Delete or overwrite a note."
        self.notes[key] = str(content)[:MAX_NOTE_CHARS]
        self.stats["note_writes"] += 1
        cut = " (truncated to 1500 characters)" if len(str(content)) > MAX_NOTE_CHARS else ""
        return f"Saved note '{key}'{cut}. {len(self.notes)} notes stored."

    def t_read_note(self, key=""):
        self.stats["note_reads"] += 1
        key = (key or "").strip()
        if key in self.notes:
            return self.notes[key]
        return f"Error: no note '{key}'. Keys: {', '.join(self.notes) or 'none'}."

    def t_list_notes(self):
        self.stats["note_reads"] += 1
        if not self.notes:
            return "No notes saved."
        return "Notes:\n" + "\n".join(f"  {k}: {v[:70].replace(chr(10), ' ')}" for k, v in self.notes.items())


def parse_args(raw):
    """Arguments arrive as a JSON string (OpenAI) or a dict (some servers)."""
    if isinstance(raw, dict):
        return raw, None
    if raw in (None, ""):
        return {}, None
    try:
        val = json.loads(raw)
    except json.JSONDecodeError as e:
        return None, f"Error: arguments are not valid JSON ({e.msg})."
    if not isinstance(val, dict):
        return None, "Error: arguments must be a JSON object."
    return val, None
