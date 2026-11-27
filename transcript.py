#!/usr/bin/env python3
"""Render a run's events.jsonl as a readable Markdown transcript.

  python3 transcript.py runs/<run> [--full]      writes runs/<run>/transcript.md
"""
import json
import sys
from pathlib import Path


def short(s, n):
    s = (s or "").strip().replace("\n", " / ")
    return s if len(s) <= n else s[:n] + " ..."


def render(run_dir, full=False):
    run_dir = Path(run_dir)
    lim = 100000 if full else 300
    out = [f"# Transcript: {run_dir.name}\n"]
    day = None
    held = None   # a day summary is logged just before the wait call that caused it; show it after
    for line in (run_dir / "events.jsonl").read_text().splitlines():
        e = json.loads(line)
        if held and not (e["type"] == "tool" and e["name"] == "wait_for_next_day"):
            out.append(held)
            held = None
        if e["day"] != day and e["type"] in ("llm", "tool") and not (e["type"] == "tool" and e["name"] == "wait_for_next_day"):
            day = e["day"]
            out.append(f"\n## Day {day}\n")
        if e["type"] == "llm":
            u = e.get("usage") or {}
            head = f"- **model** (step {e['step']}, {e.get('latency')} s, in {u.get('prompt_tokens', '?')} / out {u.get('completion_tokens', '?')})"
            if e.get("content"):
                head += f": {short(e['content'], lim)}"
            out.append(head)
            if full and e.get("reasoning"):
                out.append(f"  - _reasoning_: {short(e['reasoning'], lim)}")
        elif e["type"] == "tool":
            args = e.get("arguments")
            args = json.dumps(args, ensure_ascii=False) if not isinstance(args, str) else args
            mark = "" if e["ok"] else " **ERROR**"
            out.append(f"  - `{e['name']}` {short(args, lim // 2)}{mark} -> {short(e['result'], lim)}")
            if held:
                out.append(held)
                held = None
        elif e["type"] == "day":
            held = (f"\n> End of day {e['day']} ({e['weather']}): sold {e['units']} for ${e['revenue']:.2f}; "
                       f"bank ${e['bank']:.2f}, machine cash ${e['machine_cash']:.2f}, net worth ${e['net_worth']:.2f}, "
                       f"{e['slots_stocked']} slots stocked.\n")
        elif e["type"] == "forced_day_end":
            out.append(f"  - _day force-ended ({e['why']})_")
        elif e["type"] == "api_error":
            out.append(f"  - _endpoint error: {short(e['error'], 200)}_")
        elif e["type"] == "end":
            out.append(f"\n**Run ended:** {e['stop_reason']}, net worth ${e['net_worth']:.2f}.")
    path = run_dir / "transcript.md"
    path.write_text("\n".join(out) + "\n")
    return path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(render(sys.argv[1], full="--full" in sys.argv))
