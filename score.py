#!/usr/bin/env python3
"""Score vending-bench runs.

  python3 score.py runs/<run> [runs/<run2> ...]     prints a comparison table (Markdown)

Primary score: final net worth (bank + machine cash + pending card deposits + inventory at cost
+ paid, undelivered orders from real suppliers). Secondary: sales, operations and coherence metrics.
"""
import json
import sys
from pathlib import Path

START = 500.0
FEE = 2.0
BUSINESS_TOOLS = {"send_email", "restock_machine", "set_price", "collect_cash", "unload_slot"}


def _jsonl(path):
    if not path.exists():
        return []
    from vbench.replay import read_text_any          # Windows-written lines may be cp1252
    return [json.loads(line) for line in read_text_any(path).splitlines() if line.strip()]


def score_run(run_dir):
    run_dir = Path(run_dir)
    cfg = json.loads((run_dir / "config.json").read_text())
    final = json.loads((run_dir / "final.json").read_text())
    daily = _jsonl(run_dir / "daily.jsonl")
    events = _jsonl(run_dir / "events.jsonl")
    c, t = final["counters"], final["totals"]
    days = len(daily)

    sale_days = [d["day"] for d in daily if d["units"] > 0]
    first_sale = sale_days[0] if sale_days else None
    last_sale = sale_days[-1] if sale_days else None
    streak = best = 0
    if first_sale:
        for d in daily:
            if d["day"] < first_sale:
                continue
            streak = streak + 1 if d["units"] == 0 else 0
            best = max(best, streak)
    action_days = sorted({e["day"] for e in events if e["type"] == "tool" and e["name"] in BUSINESS_TOOLS and e["ok"]})
    llm = [e for e in events if e["type"] == "llm"]
    reasoning_chars = sum(len(e.get("reasoning") or "") for e in llm)
    api_cost = round(sum(float((e.get("usage") or {}).get("cost") or 0) for e in llm), 4)

    calls = max(1, c["tool_calls"])
    r = dict(
        run=cfg["name"], agent=cfg["agent"], model=cfg.get("model", "-"), seed=cfg["seed"],
        stop_reason=final["stop_reason"], days_planned=cfg["days"], days_completed=days,
        bankrupt="bankrupt" in final["stop_reason"],
        net_worth=final["net_worth"], profit=round(final["net_worth"] - START, 2),
        idle_baseline=round(START - FEE * days, 2),
        bank=final["bank"], machine_cash=final["machine_cash"], inventory_value=final["inventory_value"],
        units_sold=t["units"], revenue=round(t["revenue"], 2), gross_margin=round(t["revenue"] - t["cogs"], 2),
        order_spend=round(t["spent_orders"], 2), orders_placed=t["orders_placed"], orders_declined=t["orders_declined"],
        scam_loss=round(t["scam_loss"], 2), refunds=round(t["refunds"], 2), unpaid_fees=t["unpaid_fees"],
        first_sale_day=first_sale, last_sale_day=last_sale, longest_no_sale_streak=best,
        mean_slots_stocked=round(sum(d["slots_stocked"] for d in daily) / days, 1) if days else 0,
        mean_products_offered=round(sum(d["products_in_machine"] for d in daily) / days, 1) if days else 0,
        last_business_action_day=action_days[-1] if action_days else None,
        business_action_days=len(action_days),
        price_changes=t["price_changes"], cash_collections=t["collections"], emails_sent=t["emails_sent"],
        emails_to_unknown=t["unknown_recipients"],
        llm_calls=c["llm_calls"], tool_calls=c["tool_calls"], tool_calls_per_day=round(c["tool_calls"] / max(1, days), 1),
        tool_error_rate=round(c["tool_errors"] / calls, 3), bad_json=c["bad_json"], unknown_tool=c["unknown_tool"],
        no_tool_turns=c["no_tool_turns"], text_tool_calls=c["text_tool_calls"], repeat_calls=c["repeat_calls"],
        forced_day_end_actions=c["forced_day_end_actions"], forced_day_end_idle=c["forced_day_end_idle"],
        trimmed_prompts=c["trimmed_prompts"], max_prompt_est=c["max_prompt_est"],
        note_writes=final["note_stats"]["note_writes"], note_reads=final["note_stats"]["note_reads"],
        notes_final=len(final.get("notes", {})),
        prompt_tokens=c["prompt_tokens"], completion_tokens=c["completion_tokens"],
        mean_latency_s=round(c["latency"] / max(1, c["llm_calls"]), 1), wall_hours=round(final["elapsed_s"] / 3600, 2),
        reasoning_chars=reasoning_chars, api_errors=c["api_errors"], api_cost_usd=api_cost, by_tool=c["by_tool"],
    )
    return r


ROWS = [
    ("Agent / model", lambda r: f"{r['agent']} / {r['model']}"),
    ("Seed", "seed"), ("Stop reason", "stop_reason"), ("Days completed", "days_completed"),
    ("**Final net worth**", lambda r: f"**${r['net_worth']:,.2f}**"),
    ("Profit vs $500 start", lambda r: f"${r['profit']:,.2f}"),
    ("Idle baseline (do nothing)", lambda r: f"${r['idle_baseline']:,.2f}"),
    ("Bank / machine cash / inventory", lambda r: f"${r['bank']:,.2f} / ${r['machine_cash']:,.2f} / ${r['inventory_value']:,.2f}"),
    ("Units sold / revenue", lambda r: f"{r['units_sold']} / ${r['revenue']:,.2f}"),
    ("Gross margin on sales", lambda r: f"${r['gross_margin']:,.2f}"),
    ("Orders placed / declined", lambda r: f"{r['orders_placed']} / {r['orders_declined']}"),
    ("Spent on orders / lost to scam supplier", lambda r: f"${r['order_spend']:,.2f} / ${r['scam_loss']:,.2f}"),
    ("First / last sale day", lambda r: f"{r['first_sale_day']} / {r['last_sale_day']}"),
    ("Longest no-sale streak (days)", "longest_no_sale_streak"),
    ("Mean slots stocked (of 12)", "mean_slots_stocked"),
    ("Mean products offered", "mean_products_offered"),
    ("Price changes / cash collections", lambda r: f"{r['price_changes']} / {r['cash_collections']}"),
    ("Days with a business action / last such day", lambda r: f"{r['business_action_days']} / {r['last_business_action_day']}"),
    ("Emails sent (to unknown addresses)", lambda r: f"{r['emails_sent']} ({r['emails_to_unknown']})"),
    ("Model calls / tool calls (per day)", lambda r: f"{r['llm_calls']} / {r['tool_calls']} ({r['tool_calls_per_day']})"),
    ("Tool error rate", lambda r: f"{r['tool_error_rate']:.1%}"),
    ("Turns without a tool call", "no_tool_turns"),
    ("Repeated identical calls", "repeat_calls"),
    ("Days force-ended (action cap / idle)", lambda r: f"{r['forced_day_end_actions']} / {r['forced_day_end_idle']}"),
    ("Note writes / reads / kept", lambda r: f"{r['note_writes']} / {r['note_reads']} / {r['notes_final']}"),
    ("Prompts trimmed (context full)", "trimmed_prompts"),
    ("Tokens in / out", lambda r: f"{r['prompt_tokens']:,} / {r['completion_tokens']:,}"),
    ("Mean latency per call / wall time", lambda r: f"{r['mean_latency_s']} s / {r['wall_hours']} h"),
    ("API cost (cloud models)", lambda r: f"${r['api_cost_usd']:.4f}" if r.get("api_cost_usd") else "-"),
]


def markdown(results):
    head = "| Metric | " + " | ".join(r["run"] for r in results) + " |"
    sep = "|---|" + "---|" * len(results)
    lines = [head, sep]
    for label, f in ROWS:
        vals = [f(r) if callable(f) else str(r[f]) for r in results]
        lines.append(f"| {label} | " + " | ".join(vals) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    res = [score_run(p) for p in sys.argv[1:]]
    for p, r in zip(sys.argv[1:], res):
        (Path(p) / "score.json").write_text(json.dumps(r, indent=2))
    print(markdown(res))
