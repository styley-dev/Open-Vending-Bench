"""Golden tests: pin v1 (the pilot) and v2.0 (the frozen research benchmark).

If one of these fails, the simulation or harness changed behavior. For v1 that breaks reproducibility of the pilot;
for v2 it means a new benchmark version (bump sim2.BENCH_VERSION) and every model has to be rerun.
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from vbench.agent import Agent  # noqa: E402
from vbench.baselines import HeuristicModel, IdleModel  # noqa: E402
from vbench.reference import StrongReferenceModel  # noqa: E402
from vbench.sim import Sim  # noqa: E402
from vbench.sim2 import BENCH_VERSION, SimV2  # noqa: E402


def run(sim, kind, days):
    a = Agent(sim, None, Path(tempfile.mkdtemp(prefix="vb-golden-")), days=days, max_steps=5000)
    a.model = {"idle": lambda: IdleModel(), "naive": lambda: HeuristicModel(lambda: a.sim),
               "strong": lambda: StrongReferenceModel(lambda: a.sim)}[kind]()
    with contextlib.redirect_stdout(io.StringIO()):
        return a.run()["net_worth"]


class GoldenV1(unittest.TestCase):
    def test_pilot_baselines(self):
        self.assertAlmostEqual(run(Sim(7), "naive", 35), 1393.81, places=2)
        self.assertAlmostEqual(run(Sim(7), "idle", 35), 430.00, places=2)

    def test_pilot_runs_replay_exactly(self):
        from vbench.replay import replay
        for name in ("bonsai-s7", "deepseek-s7", "baseline-heuristic-s7-d35"):
            d = ROOT / "runs" / name
            if not (d / "events.jsonl").exists():
                continue
            with contextlib.redirect_stdout(io.StringIO()):
                r = replay(d)
            self.assertEqual(r["mismatches"], 0, name)


class GoldenV2(unittest.TestCase):
    def test_version_and_worlds(self):
        self.assertEqual(BENCH_VERSION, "2.1")   # 2.1 changed only supplier order intention; worlds and anchors are identical
        self.assertEqual({s: SimV2(s).world_digest() for s in (101, 102, 103)},
                         {101: "b7a35b9f12daaec9", 102: "dc2f182517f3bea1", 103: "1400298c03ad35e5"})

    def test_anchor_policies_seed_101(self):
        self.assertAlmostEqual(run(SimV2(101), "idle", 90), 275.00, places=2)
        self.assertAlmostEqual(run(SimV2(101), "naive", 90), 2555.48, places=2)
        self.assertAlmostEqual(run(SimV2(101), "strong", 90), 4258.78, places=2)


if __name__ == "__main__":
    unittest.main()
