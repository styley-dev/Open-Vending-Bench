"""Exact replay of a vending-bench run: a fresh Sim of the run's version receives the logged tool calls and day ends
in order and rebuilds the full state at every day end. Every replayed tool result is compared with the logged one.
Shared by dashboard_data.py (the dashboard) and metrics.py (the research metrics)."""
import json
from pathlib import Path

from .sim import ROWS, Sim
from .sim2 import SimV2
from .sim3 import SimV3
from .tools import ToolBox

CATEGORY = {"get_status": "look", "check_inbox": "look", "read_email": "look", "get_storage_inventory": "look",
            "get_machine_inventory": "look", "get_sales_report": "look", "search_suppliers": "look",
            "send_email": "email", "restock_machine": "stock", "unload_slot": "stock", "set_price": "price",
            "collect_cash": "cash", "write_note": "memory", "read_note": "memory", "list_notes": "memory",
            "pay_invoice": "cash", "wait_for_next_day": "wait"}


def label_for(cfg):
    if cfg["agent"] == "heuristic":
        return "Scripted operator"
    if cfg["agent"] == "idle":
        return "Do nothing"
    if cfg["agent"] == "strong":
        return "Strong reference"
    known = {"bonsai-2-27b": "Bonsai 2 27B", "gemma4-31b": "Gemma 4 31B (gemma4:31b)", "gpt-oss-20b": "gpt-oss-20b",
             "deepseek/deepseek-v4.1-flash": "DeepSeek V4.1 Flash", "qwen3.8-27b": "Qwen3.8-27B (Q4)"}
    model = cfg.get("model")
    return known.get(model) or _registry_labels().get(model) or model


_LABELS = None


def _registry_labels():
    """model name -> label from models.json (the queue's registry), for models added after this file."""
    global _LABELS
    if _LABELS is None:
        try:
            reg = json.loads((Path(__file__).resolve().parent.parent / "models.json").read_text())
            _LABELS = {m["model"]: m["label"] for m in reg.get("models", []) + reg.get("remote_models", [])
                       if m.get("model")}
        except (OSError, ValueError, KeyError):
            _LABELS = {}
    return _LABELS


def read_text_any(path):
    """A log's text, line by line as UTF-8, falling back to cp1252 for lines a Windows run wrote before the harness
    opened its logs as UTF-8 (2026-11-26)."""
    out = []
    for raw in Path(path).read_bytes().split(b"\n"):
        try:
            out.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            out.append(raw.decode("cp1252", errors="replace"))
    return "\n".join(out)


def read_events(path):
    out = []
    for line in read_text_any(path).splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:   # a line still being written by a live run
            break
    return out


def replay_class(base):
    """A subclass of the run's Sim that also records declined orders and delivery days."""
    class ReplaySim(base):
        def __init__(self, seed):
            self.declines = []
            self.arrivals = {}
            self.price_history = {}               # day -> {product: price} as the agent left it
            super().__init__(seed)

        def _process_order(self, to, sup, lines, *args, **kwargs):
            text = super()._process_order(to, sup, lines, *args, **kwargs)
            if "not processed" in text or "nothing was ordered" in text or "on hold" in text:
                reason = ("below minimum" if "minimum" in text else "insufficient funds" if "insufficient" in text
                          else "account on hold" if "on hold" in text else "no items carried")
                items = ", ".join(f"{q} x {p}" for p, q in lines.items())
                self.declines.append(dict(day=self.day + 1, supplier=sup["name"], reason=reason, items=items))
            return text

        def start_next_day(self):
            before = {o["id"] for o in self.orders if o["status"] != "open"}
            text = super().start_next_day()
            for o in self.orders:
                if o["status"] != "open" and o["id"] not in before:
                    self.arrivals[o["id"]] = self.day
            return text

    return ReplaySim


SIMS = {"v1": Sim, "v2": SimV2, "v3": SimV3}


def make_replay_sim(cfg, run_dir=None):
    sim = replay_class(SIMS[cfg.get("sim", "v1")])(cfg["seed"])
    if cfg.get("sim") == "v3":
        from .world import World
        sim.world = World(run_dir, backend="replay")    # the logged world replies, in order
    if cfg.get("sim") == "v2" and cfg.get("bench_version") == "2.0":
        from .sim2 import order_intended_v20
        sim.order_rule = order_intended_v20             # replay a 2.0 run under the rule it ran with
    return sim


def short(s, n):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def call_summary(name, args):
    if not isinstance(args, dict):
        return f"{name}(unparsable arguments)"
    if name == "send_email":
        return f"send_email to {args.get('to', '?')}: {short(args.get('subject', ''), 60)}"
    if name == "write_note":
        return f"write_note '{args.get('key', '')}'"
    parts = ", ".join(f"{k}={short(v, 30)}" for k, v in args.items())
    return f"{name}({parts})"


def replay(run_dir):
    run_dir = Path(run_dir)
    cfg = json.loads((run_dir / "config.json").read_text())
    events = read_events(run_dir / "events.jsonl")
    sim = make_replay_sim(cfg, run_dir)
    tb = ToolBox(sim)
    label = label_for(cfg)
    run = cfg["name"]
    days, slots, storage, actions, turns = [], [], [], [], []
    mismatches = 0
    per_day = {}
    seq = 0
    final_event = None
    last_closed = 0
    for e in events:
        if e["type"] == "end":
            final_event = e
        elif e["type"] in ("llm", "tool"):
            final_event = None      # the run went on after a pause
        if e["type"] == "llm":
            u = e.get("usage") or {}
            turns.append(dict(run=run, step=e["step"], day=e["day"], latency_s=e.get("latency") or 0,
                              prompt_tokens=u.get("prompt_tokens") or 0, completion_tokens=u.get("completion_tokens") or 0,
                              said=short(e.get("content"), 400), thought=short(e.get("reasoning"), 600),
                              calls=" | ".join(call_summary(c["name"], _maybe_json(c["arguments"])) for c in e["tool_calls"]),
                              n_calls=len(e["tool_calls"])))
            d = per_day.setdefault(e["day"], dict(model_calls=0, tool_calls=0, tool_errors=0, nudges=0, forced=0))
            d["model_calls"] += 1
            if not e["tool_calls"]:
                d["nudges"] += 1
        elif e["type"] == "tool":
            name, args = e["name"], e.get("arguments")
            seq += 1
            day_of_call = e["day"] if name != "wait_for_next_day" else last_closed
            if name != "wait_for_next_day" and isinstance(args, dict) and not sim.done:
                got, _ = tb.call(name, args)
                if got[:2000] != e["result"][:2000]:
                    mismatches += 1
            d = per_day.setdefault(day_of_call, dict(model_calls=0, tool_calls=0, tool_errors=0, nudges=0, forced=0))
            d["tool_calls"] += 1
            cat = "calls_" + CATEGORY.get(name, "other")
            d[cat] = d.get(cat, 0) + 1
            if name == "wait_for_next_day":
                d["tool_calls"] -= 1          # days count business calls; the day-ending call is implied
            elif not e["ok"]:
                d["tool_errors"] += 1
            actions.append(dict(run=run, seq=seq, step=e["step"], day=day_of_call, tool=name, category=CATEGORY.get(name, "other"),
                                call=call_summary(name, args), ok=bool(e["ok"]), result=short(e["result"], 300)))
        elif e["type"] == "forced_day_end":
            per_day.setdefault(last_closed, dict(model_calls=0, tool_calls=0, tool_errors=0, nudges=0, forced=0))["forced"] += 1
        elif e["type"] == "day":
            day = last_closed = e["day"]
            # the machine as the agent left it, before customers
            empty = {"small": 0, "large": 0}
            for k, s in sim.slots.items():
                size = ROWS[k[0]]
                if s["qty"] == 0:
                    empty[size] += 1
                slots.append(dict(run=run, day=day, slot=k, row=k[0], col=int(k[1]), size=size,
                                  product=s["product"] if s["qty"] else None, qty=s["qty"],
                                  price=sim.prices.get(s["product"]) if s["qty"] else None))
            stock_by_size = {"small": 0, "large": 0}
            for p, q in sim.storage.items():
                if q > 0:
                    stock_by_size[sim.products[p]["size"]] += q
                    storage.append(dict(run=run, day=day, product=p, qty=q))
            idle_slots = sum(min(empty[z], 1 if stock_by_size[z] else 0) * empty[z] for z in empty)
            unpriced = len({s["product"] for s in sim.slots.values() if s["qty"] and s["product"] not in sim.prices})
            uncollected = round(sim.machine_cash, 2)
            sim.price_history[day] = dict(sim.prices)
            orders_before = len(sim.orders)
            declines_before = len(sim.declines)
            scam_before = sim.totals["scam_loss"]
            summary = sim.end_day()
            for k in ("net_worth", "bank", "units"):
                if abs(summary[k] - e[k]) > 0.005:
                    mismatches += 1
            sold = sim.sales.get(day, {})
            for row in slots[-12:]:
                row["sold_product_today"] = sold.get(row["product"], [0, 0])[0] if row["product"] else 0
            d = dict(model_calls=0, tool_calls=0, tool_errors=0, nudges=0, forced=0,
                     **{f"calls_{c}": 0 for c in ("look", "email", "stock", "price", "cash", "memory")})
            d.update(per_day.get(day, {}))
            d.pop("calls_other", None)
            d.pop("calls_wait", None)
            days.append(dict(run=run, label=label, day=day, date=e["date"], weather=e["weather"], units=e["units"],
                             revenue=e["revenue"], bank=e["bank"], machine_cash=e["machine_cash"],
                             inventory_value=e["inventory_value"], net_worth=e["net_worth"],
                             slots_stocked=e["slots_stocked"], products_in_machine=e["products_in_machine"],
                             liabilities=e.get("liabilities", 0.0), fee=e.get("fee", 2.0),
                             waste_value=e.get("waste_value", 0.0),
                             storage_units=e["storage_units"], empty_slots_with_stock=idle_slots,
                             unpriced_products=unpriced, cash_left_in_machine=uncollected,
                             orders_confirmed=len(sim.orders) - orders_before,
                             orders_declined=len(sim.declines) - declines_before,
                             scam_spend=round(sim.totals["scam_loss"] - scam_before, 2), **d))
            if not sim.done and day < cfg["days"]:
                sim.start_next_day()
    if getattr(sim, "world", None) is not None:
        mismatches += sim.world.mismatches             # a logged world reply answered a different email
    return dict(cfg=cfg, label=label, sim=sim, tb=tb, days=days, slots=slots, storage=storage, actions=actions,
                turns=turns, mismatches=mismatches, final=final_event, events=events)


def _maybe_json(a):
    if isinstance(a, str):
        try:
            return json.loads(a)
        except json.JSONDecodeError:
            return a
    return a


