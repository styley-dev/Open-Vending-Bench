#!/usr/bin/env python3
"""Run the six Claude agent runs on bench v3 through the claude CLI adapter, one at a time, then stop.

  python3 claude_runs.py            # Haiku 5.5 s101-s103, then Sonnet 5.5 s101-s103; resumable
  python3 claude_runs.py --status   # where each run stands and the list-price spend so far

The study ran exactly these six Claude runs and no others:
- the same v3 protocol as every model (90 days, 1,500 calls at most, 12 hours at most per run);
- it starts vbench/claude_endpoint.py (effort medium) on 127.0.0.1:18095 if it isn't up;
- a run paused by endpoint errors (for example a usage limit) is resumed after 30 minutes, up to 16 times;
- a run that crashes is retried twice from its checkpoint, then the runner ends early with the reason;
- no spending cap; the list-price total of the agent calls (from runs/claude_endpoint.jsonl) is only logged,
  for the usage report.
Log: runs/claude_runs.log.
"""
import json
import signal
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
LOG = RUNS / "claude_runs.log"
EP_LOG = RUNS / "claude_endpoint.jsonl"
PORT = 18095
ENDPOINT = f"http://127.0.0.1:{PORT}"
JOBS = [("claude-haiku-5.5", "claude-haiku-5-5", s) for s in (101, 102, 103)] + \
       [("claude-sonnet-5.5", "claude-sonnet-5-5", s) for s in (101, 102, 103)]
stopping = False


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def spend():
    total = 0.0
    if EP_LOG.exists():
        for line in EP_LOG.read_text(encoding="utf-8").splitlines():
            try:
                total += json.loads(line).get("list_cost_usd") or 0.0
            except json.JSONDecodeError:
                pass
    return total


def state(mid, seed):
    d = RUNS / "v3" / mid / f"s{seed}"
    try:
        fin = json.loads((d / "final.json").read_text())
    except (OSError, ValueError):
        fin = None
    reason = (fin or {}).get("stop_reason", "")
    if fin and not reason.startswith("paused") and "endpoint" not in reason:
        return "done", reason, fin.get("day")
    if (d / "checkpoint.pkl").exists():
        return "resume", reason, (fin or {}).get("day")
    return "new", reason, None


def endpoint_up():
    try:
        with urllib.request.urlopen(ENDPOINT + "/health", timeout=5) as r:
            return r.status == 200
    except OSError:
        return False


def ensure_endpoint():
    if endpoint_up():
        return None
    p = subprocess.Popen([sys.executable, "-u", "-m", "vbench.claude_endpoint", "--port", str(PORT), "--effort", "medium"],
                         cwd=str(HERE), stdout=open(RUNS / "claude_endpoint.out", "a"), stderr=subprocess.STDOUT)
    for _ in range(30):
        if endpoint_up():
            log(f"claude endpoint started (pid {p.pid})")
            return p
        time.sleep(1)
    raise SystemExit("the claude endpoint did not come up")


def run_once(mid, name, seed):
    """Start or resume one run and watch it; returns its state afterwards."""
    st, _, _ = state(mid, seed)
    run_name = f"v3/{mid}/s{seed}"
    if st == "resume":
        cmd = [sys.executable, "-u", "run.py", "--resume", str(RUNS / "v3" / mid / f"s{seed}"), "--max-hours", "12"]
    else:
        cmd = [sys.executable, "-u", "run.py", "--agent", "llm", "--sim", "v3", "--days", "90", "--seed", str(seed),
               "--max-steps", "1500", "--endpoint", ENDPOINT, "--model", name, "--max-hours", "12", "--name", run_name]
    (RUNS / "v3" / mid).mkdir(parents=True, exist_ok=True)
    with open(RUNS / "v3" / mid / f"s{seed}.log", "a", encoding="utf-8") as lf:
        p = subprocess.Popen(cmd, cwd=str(HERE), stdout=lf, stderr=subprocess.STDOUT)
        log(f"{run_name}: {'resumed' if st == 'resume' else 'started'} (pid {p.pid}); spend so far ${spend():.2f}")
        while p.poll() is None:
            time.sleep(30)
            if stopping:
                p.send_signal(signal.SIGTERM)
                p.wait()
                break
    after, reason, day = state(mid, seed)
    log(f"{run_name}: exited ({after}, day {day}, {reason or 'no final.json'})")
    return after


def main():
    global stopping
    if "--status" in sys.argv:
        for mid, _, seed in JOBS:
            print(f"v3/{mid}/s{seed}", *state(mid, seed))
        print(f"list-price spend of agent calls: ${spend():.2f} (no cap)")
        return
    signal.signal(signal.SIGTERM, lambda *a: globals().__setitem__("stopping", True))
    log(f"claude runs: started (pid {__import__('os').getpid()}); spend so far ${spend():.2f}")
    ep = ensure_endpoint()
    try:
        for mid, name, seed in JOBS:
            waits = crashes = 0
            while not stopping:
                st, reason, _ = state(mid, seed)
                if st == "done":
                    break
                out = run_once(mid, name, seed)
                if out in ("done",) or stopping:
                    break
                _, reason, _ = state(mid, seed)
                if "endpoint" in reason:
                    waits += 1
                    if waits > 16:
                        log(f"claude runs: ended early: v3/{mid}/s{seed} kept failing on the endpoint ({reason})")
                        return
                    log(f"v3/{mid}/s{seed}: endpoint errors (maybe a usage limit); retry {waits} of 16 in 30 minutes")
                    for _ in range(60):
                        if stopping:
                            break
                        time.sleep(30)
                    ensure_endpoint()
                    continue
                crashes += 1
                if crashes > 2:
                    log(f"claude runs: ended early: v3/{mid}/s{seed} stopped without finishing 3 times ({reason or 'no final.json'})")
                    return
                log(f"v3/{mid}/s{seed}: stopped without finishing; retry {crashes} of 2")
        log("claude runs: stopped by a signal" if stopping else f"claude runs: all six done; spend ${spend():.2f}")
    finally:
        if ep is not None:
            ep.terminate()


if __name__ == "__main__":
    main()
