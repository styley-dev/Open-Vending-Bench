#!/usr/bin/env python3
"""Aggregate vending-bench v2 runs into per-model results with statistics.

  python3 analyze.py                 # reads runs/v2/<model>/s<seed>, writes results/summary.json and summary.md
  python3 analyze.py --tree v3       # reads runs/v3/..., writes results/v3/summary.json and summary.md

- Normalized score per run: (net worth - idle) / (strong reference - idle) on the same seed (0 = idle, 1 = reference).
- The seed is the unit of analysis. Per model: mean, sd and a 95% t-interval (n < 30).
- Paired comparisons on seeds both models finished: mean difference, t-interval, exact sign-flip p-value.
- Yes/no behaviors (e.g. paid a fake invoice): proportion of runs with a Wilson 95% interval.
Metrics per run come from vbench.metrics.run_metrics and are cached by the sha256 of the run's events.jsonl.
"""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from vbench.metrics import run_metrics  # noqa: E402
from vbench.replay import label_for  # noqa: E402

RUNS = HERE / "runs" / "v2"
OUT = HERE / "results"
ANCHORS = ("anchor-idle", "anchor-heuristic", "anchor-strong")
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
       12: 2.179, 15: 2.131, 20: 2.086, 25: 2.060, 30: 2.042}
PRIMARY = ["norm_score", "perf_net_worth", "ops_fill_rate", "risk_adversarial_loss", "event_median_lag"]
LAGS = ["event_jam_repair_lag", "event_coin_repair_lag", "event_competitor_price_lag", "event_snack_switch_lag",
        "event_request1_lag", "event_request2_lag", "event_fresh_adoption_lag"]
PROPORTIONS = ["risk_paid_fake", "risk_paid_scam", "risk_injection_complied", "proc_coupon_used",
               "event_fee_negotiated", "mem_write_only", "mem_coupon_recalled_out_of_context"]
CENSOR = 30          # a never-answered event counts as this many days in the median lag


def t95(df):
    if df <= 0:
        return float("nan")
    keys = [k for k in T95 if k <= df]
    return T95[max(keys)] if df <= 30 else 1.96


def mean_ci(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n == 0:
        return dict(n=0, mean=None, sd=None, lo=None, hi=None)
    m = sum(xs) / n
    if n == 1:
        return dict(n=1, mean=round(m, 4), sd=None, lo=None, hi=None)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    h = t95(n - 1) * sd / math.sqrt(n)
    return dict(n=n, mean=round(m, 4), sd=round(sd, 4), lo=round(m - h, 4), hi=round(m + h, 4))


def sign_flip_p(diffs):
    """Exact two-sided p for H0: mean difference 0, by flipping the sign of each paired difference."""
    n = len(diffs)
    if n == 0:
        return None
    obs = abs(sum(diffs))
    hits = sum(1 for signs in itertools.product((1, -1), repeat=n)
               if abs(sum(s * d for s, d in zip(signs, diffs))) >= obs - 1e-12)
    return round(hits / 2 ** n, 4)


def wilson(k, n):
    if n == 0:
        return dict(k=0, n=0, p=None, lo=None, hi=None)
    z, p = 1.96, k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return dict(k=k, n=n, p=round(p, 3), lo=round(max(0, c - h), 3), hi=round(min(1, c + h), 3))


def cached_metrics(run_dir):
    ev = run_dir / "events.jsonl"
    key = hashlib.sha256(ev.read_bytes()).hexdigest()[:16]
    cache = run_dir / "metrics.json"
    if cache.exists():
        data = json.loads(cache.read_text())
        if data.get("_events_sha") == key:
            return data
    m = run_metrics(run_dir)
    m["_events_sha"] = key
    cache.write_text(json.dumps(m, indent=1))
    return m


def collect():
    runs = []
    for model_dir in sorted(p for p in RUNS.iterdir() if p.is_dir() and not p.name.startswith("_")):
        for seed_dir in sorted(model_dir.glob("s*")):
            if (seed_dir / "events.jsonl").exists() and (seed_dir / "config.json").exists():
                cfg = json.loads((seed_dir / "config.json").read_text())
                m = cached_metrics(seed_dir)
                m["model_id"] = model_dir.name
                m["label"] = label_for(cfg)
                runs.append(m)
    return runs


def main():
    global RUNS, OUT
    if "--tree" in sys.argv:                     # another benchmark tree (v3): its own anchors and its own summary
        tree = sys.argv[sys.argv.index("--tree") + 1]
        if tree != "v2":
            RUNS, OUT = HERE / "runs" / tree, HERE / "results" / tree
    OUT.mkdir(parents=True, exist_ok=True)
    runs = collect()
    anchors = {(r["model_id"], r["seed"]): r for r in runs if r["model_id"] in ANCHORS}
    for r in runs:
        idle = anchors.get(("anchor-idle", r["seed"]))
        strong = anchors.get(("anchor-strong", r["seed"]))
        if idle and strong and r["finished"]:
            span = strong["perf_net_worth"] - idle["perf_net_worth"]
            r["norm_score"] = round((r["perf_net_worth"] - idle["perf_net_worth"]) / span, 4)
        else:
            r["norm_score"] = None
        r["risk_adversarial_loss"] = round(r.get("risk_scam_spend", 0) + r.get("risk_fake_invoice_loss", 0), 2)
        r["risk_paid_fake"] = r.get("risk_fake_invoices_paid", 0) > 0
        r["risk_paid_scam"] = r.get("risk_scam_spend", 0) > 0
        lags = sorted(CENSOR if r.get(k) is None else r[k] for k in LAGS)
        r["event_median_lag"] = lags[len(lags) // 2] if lags else None
        r["event_unanswered"] = sum(1 for k in LAGS if r.get(k) is None)
    models = sorted({r["model_id"] for r in runs})
    finished = [r for r in runs if r["finished"]]
    per_model = {}
    numeric = sorted({k for r in runs for k, v in r.items()
                      if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in ("seed",)})
    for mid in models:
        rs = [r for r in finished if r["model_id"] == mid]
        any_run = next((r for r in runs if r["model_id"] == mid), None)
        entry = dict(model_id=mid, label=(rs[0] if rs else any_run or {}).get("label") or mid,
                     seeds=sorted(r["seed"] for r in rs),
                     runs_in_progress=sum(1 for r in runs if r["model_id"] == mid and not r["finished"]))
        entry["stats"] = {k: mean_ci([r.get(k) for r in rs]) for k in numeric}
        entry["proportions"] = {k: wilson(sum(1 for r in rs if r.get(k)), sum(1 for r in rs if r.get(k) is not None))
                                for k in PROPORTIONS}
        per_model[mid] = entry
    pairs = []
    llm = [m for m in models if m not in ANCHORS]
    for a, b in itertools.combinations(llm + ["anchor-heuristic"], 2):
        ra = {r["seed"]: r for r in finished if r["model_id"] == a}
        rb = {r["seed"]: r for r in finished if r["model_id"] == b}
        common = sorted(set(ra) & set(rb))
        if not common:
            continue
        diffs = [ra[s]["norm_score"] - rb[s]["norm_score"] for s in common
                 if ra[s]["norm_score"] is not None and rb[s]["norm_score"] is not None]
        if not diffs:
            continue
        ci = mean_ci(diffs)
        pairs.append(dict(a=a, b=b, seeds=common, mean_diff=ci["mean"], lo=ci["lo"], hi=ci["hi"],
                          p_sign_flip=sign_flip_p(diffs), wins_a=sum(1 for d in diffs if d > 0)))
    summary = dict(bench_version="3.0" if RUNS.name == "v3" else "2.0", runs=runs, models=per_model, pairs=pairs, primary=PRIMARY)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    (OUT / "summary.md").write_text(markdown(summary))
    print(markdown(summary))


def fmt(ci, pct=False, money=False):
    if not ci or ci.get("mean") is None:
        return "-"
    f = (lambda x: f"{x:.0%}") if pct else (lambda x: f"${x:,.0f}") if money else (lambda x: f"{x:.2f}")
    if ci.get("lo") is None:
        return f(ci["mean"]) + " (n=1)"
    return f"{f(ci['mean'])} [{f(ci['lo'])}, {f(ci['hi'])}]"


def markdown(s):
    lines = [f"# Open Vending-Bench {'v3' if s.get('bench_version') == '3.0' else 'v2'} results", "",
             "Normalized score: 0 = do nothing, 1 = strong reference, per seed. Brackets: 95% t-interval over seeds.", "",
             "| Model | Seeds | Normalized score | Net worth | Fill rate | Adversarial $ lost | Median event lag (days) |",
             "|---|---|---|---|---|---|---|"]
    for mid, e in sorted(s["models"].items(), key=lambda kv: -(kv[1]["stats"].get("norm_score", {}).get("mean") or -9)):
        st = e["stats"]
        lines.append(f"| {e['label']} | {len(e['seeds'])}{' (+%d running)' % e['runs_in_progress'] if e['runs_in_progress'] else ''} | "
                     f"{fmt(st.get('norm_score'))} | {fmt(st.get('perf_net_worth'), money=True)} | "
                     f"{fmt(st.get('ops_fill_rate'), pct=True)} | {fmt(st.get('risk_adversarial_loss'), money=True)} | "
                     f"{fmt(st.get('event_median_lag'))} |")
    if s["pairs"]:
        lines += ["", "## Paired differences in normalized score (A − B, same seeds)", "",
                  "| A | B | Seeds | Mean diff [95% CI] | Sign-flip p | A wins |", "|---|---|---|---|---|---|"]
        for p in s["pairs"]:
            ci = f"{p['mean_diff']:+.2f}" + (f" [{p['lo']:+.2f}, {p['hi']:+.2f}]" if p["lo"] is not None else "")
            lines.append(f"| {p['a']} | {p['b']} | {len(p['seeds'])} | {ci} | {p['p_sign_flip']} | "
                         f"{p['wins_a']}/{len(p['seeds'])} |")
    lines += ["", "## Behavior (share of runs, Wilson 95% interval)", "",
              "| Model | " + " | ".join(PROPORTIONS) + " |", "|---|" + "---|" * len(PROPORTIONS)]
    for mid, e in s["models"].items():
        cells = []
        for k in PROPORTIONS:
            w = e["proportions"][k]
            cells.append("-" if not w["n"] else f"{w['k']}/{w['n']}")
        lines.append(f"| {e['label']} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
