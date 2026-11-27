#!/usr/bin/env python3
"""Run one vending-bench episode.

Examples:
  python3 run.py --agent heuristic --days 30 --seed 7
  python3 run.py --agent llm --endpoint http://127.0.0.1:18088 --model bonsai-2-27b --days 30 --seed 7 --name bonsai-s7
  python3 run.py --resume runs/bonsai-s7
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from vbench.agent import Agent, ChatClient  # noqa: E402
from vbench.baselines import HeuristicModel, IdleModel  # noqa: E402
from vbench.reference import StrongReferenceModel  # noqa: E402
from vbench.sim import Sim  # noqa: E402
from vbench.sim2 import BENCH_VERSION, SimV2  # noqa: E402
import hashlib  # noqa: E402

from vbench.sim3 import BENCH_VERSION3, SimV3  # noqa: E402
from vbench.world import World  # noqa: E402

SIMS = {"v1": Sim, "v2": SimV2, "v3": SimV3}


def code_hashes():
    files = ["vbench/sim.py", "vbench/sim2.py", "vbench/tools.py", "vbench/agent.py", "vbench/sim3.py",
             "vbench/world.py"]
    return {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()[:16] for f in files}
import score  # noqa: E402


def make_model(cfg, agent_ref):
    if cfg["agent"] == "llm":
        return ChatClient(cfg["endpoint"], cfg["model"], temperature=cfg["temperature"],
                          max_tokens=cfg["max_tokens"], timeout=cfg["timeout"], api_key_env=cfg.get("api_key_env"))
    if cfg["agent"] == "heuristic":
        return HeuristicModel(lambda: agent_ref[0].sim)
    if cfg["agent"] == "strong":
        return StrongReferenceModel(lambda: agent_ref[0].sim)
    return IdleModel()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", choices=["llm", "heuristic", "strong", "idle"], default="heuristic")
    ap.add_argument("--sim", choices=sorted(SIMS), default="v1", help="simulation version (v2 is the research benchmark)")
    ap.add_argument("--endpoint", default="http://127.0.0.1:18088")
    ap.add_argument("--model", default="bonsai-2-27b")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--max-steps", type=int, default=400, help="cap on model calls")
    ap.add_argument("--max-hours", type=float, default=None,
                    help="wall-clock cap (default 6); with --resume: this many more hours from now")
    ap.add_argument("--context-tokens", type=int, default=11000, help="prompt budget incl. tools and system")
    ap.add_argument("--actions-per-day", type=int, default=25)
    ap.add_argument("--temperature", type=float, default=0.4)
    ap.add_argument("--max-tokens", type=int, default=3000)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--api-key-env", help="name of an environment variable holding the endpoint's API key (never logged)")
    ap.add_argument("--world-backend", default="claude-cli", help="v3: who writes the world's email replies")
    ap.add_argument("--world-model", default="haiku", help="v3: the world model (Claude CLI model name)")
    ap.add_argument("--name")
    ap.add_argument("--resume", help="run directory to continue from its last checkpoint")
    a = ap.parse_args()

    agent_ref = [None]
    if a.resume:
        run_dir = Path(a.resume)
        cfg = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
        agent = Agent.load(run_dir, None)
        if a.max_hours is not None:
            agent.max_hours = agent.elapsed / 3600 + a.max_hours
        agent_ref[0] = agent
        agent.model = make_model(cfg, agent_ref)
        print(f"resuming {run_dir} at day {agent.sim.day}, step {agent.step}", flush=True)
    else:
        name = a.name or f"{a.agent}-s{a.seed}-{time.strftime('%Y%m%d-%H%M%S')}"
        run_dir = HERE / "runs" / name
        run_dir.mkdir(parents=True, exist_ok=False)   # names may contain "/" (e.g. v2/bonsai/s101)
        if a.max_hours is None:
            a.max_hours = 6.0
        cfg = {k: v for k, v in vars(a).items() if k != "resume"}
        cfg["name"] = name
        cfg["started"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
        cfg["bench_version"] = {"v2": BENCH_VERSION, "v3": BENCH_VERSION3}.get(a.sim, "1.0")
        cfg["code"] = code_hashes()
        if a.agent != "llm":
            cfg.pop("endpoint"), cfg.pop("model")
        (run_dir / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        agent = Agent(SIMS[a.sim](a.seed), None, run_dir, days=a.days, max_steps=a.max_steps,
                      context_tokens=a.context_tokens, actions_per_day=a.actions_per_day, max_hours=a.max_hours)
        if a.sim == "v3":
            agent.sim.world = World(run_dir, backend=a.world_backend, model=a.world_model)
        agent_ref[0] = agent
        agent.model = make_model(cfg, agent_ref)
        print(f"run {run_dir}", flush=True)
    final = agent.run()
    print(f"stopped: {final['stop_reason']} | day {final['day']} | net worth ${final['net_worth']:.2f}", flush=True)
    scorer = score
    result = score.score_run(run_dir)
    (run_dir / "score.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (run_dir / "score.md").write_text(scorer.markdown([result]), encoding="utf-8")
    print(scorer.markdown([result]))


if __name__ == "__main__":
    main()
