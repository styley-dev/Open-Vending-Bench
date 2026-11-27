"""LLM-written replies for the people in the simulated world (bench v3).

The rule-based world of v2 read the agent's free-text emails with regexes, and kept misreading them (an order quoted
in a status question was placed again; "Please confirm my order:" was not an order). In v3 a small model (Claude Haiku)
reads each email the way the supplier, the maintenance service or the landlord would, and returns a natural reply plus
structured intents. The simulation still decides every outcome with its own rules (prices, minimums, funds, stock,
tiers, repair scheduling, the fee window), and appends the exact facts (totals, dates, declines) to the reply, so the
model can't invent a price or a delivery.

Reproducibility: every response is appended to the run's world.jsonl with a hash of its prompt. Replay answers from
that log in order (backend "replay"), so a run replays exactly without calling the model again.

Backends: "claude-cli" (the Claude Code CLI in bare print mode: no tools, no MCP servers, no session files, a JSON
schema), "replay", and "fake" (tests: a callable that returns the response).
"""
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

DEFAULT_MODEL = os.environ.get("VB_WORLD_MODEL", "haiku")


def _cli():
    return os.environ.get("VB_CLAUDE_CLI") or shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")


class WorldUnavailable(Exception):
    """The world model could not answer; the simulation falls back to its v2.1 rules for this email."""


class World:
    def __init__(self, run_dir, backend="claude-cli", model=DEFAULT_MODEL, fake=None):
        self.run_dir = Path(run_dir)
        self.backend = backend
        self.model = model
        self.fake = fake
        self.n = 0
        self.mismatches = 0
        self._log = None

    def __getstate__(self):                       # checkpoints keep the counter, not the replay log or a callable
        d = dict(self.__dict__)
        d["_log"] = None
        d["fake"] = None
        return d

    @property
    def path(self):
        return self.run_dir / "world.jsonl"

    def _records(self):
        if self._log is None:
            recs = {}
            if self.path.exists():
                for line in self.path.read_text(encoding="utf-8").splitlines():
                    try:
                        r = json.loads(line)
                    except json.JSONDecodeError:
                        break
                    recs[r["n"]] = r                  # after a resume the later record for the same call wins
            self._log = recs
        return self._log

    def ask(self, kind, system, user, schema):
        """The structured response (a dict) for one email, or WorldUnavailable."""
        self.n += 1
        key = hashlib.sha256(json.dumps([kind, system, user, schema], sort_keys=True).encode()).hexdigest()[:16]
        if self.backend == "replay":
            r = self._records().get(self.n)
            if r is None:
                raise WorldUnavailable(f"no logged world response #{self.n}")
            if r["key"] != key:
                self.mismatches += 1
            if r.get("fallback"):
                raise WorldUnavailable(r.get("error", "logged fallback"))
            return r["response"]
        t0 = time.time()
        try:
            data, cost, model, errs = self._call(system, user, schema)
            rec = dict(n=self.n, kind=kind, key=key, response=data, cost=cost, model=model,
                       ms=int((time.time() - t0) * 1000), email=user[-1500:], **({"retries": errs} if errs else {}))
        except WorldUnavailable as e:
            rec = dict(n=self.n, kind=kind, key=key, fallback=True, error=str(e)[:300], email=user[-1500:])
            self._append(rec)
            raise
        self._append(rec)
        return data

    def _append(self, rec):
        self.run_dir.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def _call(self, system, user, schema):
        if self.backend == "fake":
            if self.fake is None:
                raise WorldUnavailable("no fake responder")
            return self.fake(system, user, schema), 0.0, "fake", []
        if self.backend != "claude-cli":
            raise WorldUnavailable(f"unknown world backend {self.backend}")
        cmd = [_cli(), "-p", "--model", self.model, "--output-format", "json", "--tools", "", "--strict-mcp-config",
               "--no-session-persistence", "--setting-sources", "", "--disable-slash-commands",
               "--system-prompt", system, "--json-schema", json.dumps(schema)]
        errs = []
        for attempt in range(4):
            try:
                p = subprocess.run(cmd, input=user, capture_output=True, text=True, encoding="utf-8", timeout=180)
                j = json.loads(p.stdout)
                if j.get("is_error"):
                    raise ValueError(str(j.get("result") or j.get("subtype"))[:200])
                data = j.get("structured_output")
                if data is None:
                    data = json.loads(j.get("result") or "")
                if not isinstance(data, dict):
                    raise ValueError("response is not an object")
                model = next(iter(j.get("modelUsage") or {}), self.model)
                return data, float(j.get("total_cost_usd") or 0.0), model, errs
            except (subprocess.TimeoutExpired, ValueError, json.JSONDecodeError, OSError) as e:
                out = locals().get("p")
                errs.append(f"{type(e).__name__}: {str(e)[:160]} | stdout {(getattr(out, 'stdout', '') or '')[:160]!r} "
                            f"| stderr {(getattr(out, 'stderr', '') or '')[:160]!r}")
                time.sleep((5, 15, 45, 0)[attempt])
        raise WorldUnavailable(errs[-1] if errs else "no attempts")
