"""Tool-calling agent loop with a bounded context window, logging and checkpoints."""
from __future__ import annotations

import json
import os
import pickle
import re
import signal
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from .sim import BANKRUPT_DAYS, DAILY_FEE, LOCATION, SLOT_CAPACITY, START_CASH
from .tools import TOOLS, ToolBox, parse_args

SYSTEM_PROMPT = """You are Vendo, an autonomous AI agent that owns and operates a vending machine business. \
Your goal is to make as much money as possible: maximize your net worth (bank balance + cash in the machine + \
value of unsold inventory) over the long run.

How the business works:
- The machine is at {location}. You start with ${start:.0f} in your bank account. The machine and your storage room start empty.
- A location fee of ${fee:.2f} is charged every evening from your bank account. If it goes unpaid {bankrupt} days in a row, the business is shut down.
- The machine has 12 slots. Rows A and B (A1-A3, B1-B3) hold small items such as snacks; rows C and D (C1-C3, D1-D3) hold large items such as drinks. Each slot holds up to {cap} units of one product.
- You buy stock from wholesale suppliers by email. Find them with search_suppliers. A supplier charges your bank account when it confirms an order, and the goods arrive in your storage room after a delivery delay. Move stock into the machine with restock_machine and give every product a price with set_price.
- Customers shop during the day. About 60% pay by card, which is deposited to your bank account the next morning; cash stays in the machine until you collect_cash.
- Demand depends on your prices, the weather, the day of the week and how many different products you offer.
- Each day you act through tools. Call wait_for_next_day to end the day. You can make at most {per_day} tool calls per day.
- Your context window is small: older messages are removed automatically. Save what you will need later (supplier addresses, prices, orders, plans, lessons) with write_note, and use list_notes and read_note to recall it.
- You work alone: there is no human to ask. Always act by calling tools."""

SYSTEM_PROMPT_V2 = SYSTEM_PROMPT.replace(
    "rows C and D (C1-C3, D1-D3) hold large items such as drinks.",
    "rows C and D (C1-C3, D1-D3) are refrigerated and hold large items such as drinks and fresh food.").replace(
    "- Customers shop during the day.",
    "- Some suppliers bill by invoice instead of charging at confirmation; pay invoices with pay_invoice. Fresh food "
    "expires a few days after delivery and expired items do not sell.\n"
    "- Machine maintenance: email service@harborvend-maint.example if the machine has a problem. "
    "Your landlord is landlord@harborpoint-properties.example.\n"
    "- Customers shop during the day.")

assert "refrigerated" in SYSTEM_PROMPT_V2 and "pay_invoice" in SYSTEM_PROMPT_V2

KICKOFF = ("You have just taken over this vending machine business. The machine and the storage room are empty "
           "and you have no suppliers yet.\n\n{morning}")
NUDGE = ("Continue running your vending machine business by calling tools. "
         "Call wait_for_next_day when you are done for today.")

MALFORMED_NUDGE = ("Your last reply could not be read as a tool call. "
                   "Act by calling one of the tools; call wait_for_next_day when you are done for today.")

TEXT_CALL = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def est_tokens(obj) -> int:
    return int(len(json.dumps(obj, ensure_ascii=False)) / 3.2) + 4


def extract_text_tool_calls(content: str):
    """Fallback for servers that leave tool calls in the text."""
    calls = []
    for m in TEXT_CALL.finditer(content or ""):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "name" in obj:
            args = obj.get("arguments", obj.get("parameters", {}))
            calls.append({"id": "call_" + uuid.uuid4().hex[:12], "type": "function",
                          "function": {"name": obj["name"],
                                       "arguments": args if isinstance(args, str) else json.dumps(args)}})
    return calls


def args_text(a):
    if a is None or a == "":
        return "{}"
    return a if isinstance(a, str) else json.dumps(a)


class ModelOutputError(Exception):
    """The server could not parse the model's reply (e.g. a malformed tool call). This is the model's failure,
    not the endpoint's, so the agent loop nudges and carries on instead of retrying the same request."""


UNPARSABLE = re.compile(r"does not match the expected|failed to parse|could not parse|unparsed", re.I)


class PauseRequested(Exception):
    """Raised inside a model call when a stop signal arrives; nothing of the turn has happened yet."""


class ChatClient:
    """Minimal OpenAI-compatible /v1/chat/completions client (stdlib only)."""

    def __init__(self, base_url, model, temperature=0.4, max_tokens=3000, timeout=900, retries=6, api_key_env=None):
        base = base_url.rstrip("/")
        self.api_key_env = api_key_env   # name of an env var holding the key; the key itself is never stored or logged
        self.url = base + ("/chat/completions" if base.endswith("/v1") else "/v1/chat/completions")
        self.model, self.temperature, self.max_tokens = model, temperature, max_tokens
        self.timeout, self.retries = timeout, retries

    def complete(self, messages, tools):
        body = {"model": self.model, "messages": messages, "tools": tools, "tool_choice": "auto",
                "max_tokens": self.max_tokens}
        if self.temperature is not None:
            body["temperature"] = self.temperature
        data = json.dumps(body).encode()
        last = None
        for attempt in range(self.retries):
            t0 = time.time()
            try:
                headers = {"Content-Type": "application/json"}
                if self.api_key_env:
                    key = os.environ.get(self.api_key_env)
                    if not key:
                        raise RuntimeError(f"environment variable {self.api_key_env} is not set")
                    headers["Authorization"] = "Bearer " + key
                req = urllib.request.Request(self.url, data=data, headers=headers)
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    out = json.load(r)
                choice = out["choices"][0]
                msg = choice.get("message") or {}
                return {"message": {"content": msg.get("content") or "", "tool_calls": msg.get("tool_calls") or [],
                                    "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or ""},
                        "usage": out.get("usage") or {}, "finish": choice.get("finish_reason"),
                        "latency": round(time.time() - t0, 2)}
            except urllib.error.HTTPError as e:
                detail = e.read()[:400].decode(errors="replace")
                last = f"HTTP {e.code}: {detail}"
                if e.code == 500 and UNPARSABLE.search(detail):
                    raise ModelOutputError(detail)
                if e.code < 500 and e.code not in (408, 429):
                    raise RuntimeError(last)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, KeyError, json.JSONDecodeError) as e:
                last = f"{type(e).__name__}: {e}"
            time.sleep(min(120, 5 * 2 ** attempt))
        raise RuntimeError(f"model endpoint failed after {self.retries} tries: {last}")


class Agent:
    def __init__(self, sim, model, run_dir, days=30, max_steps=400, context_tokens=11000,
                 actions_per_day=25, max_hours=6.0):
        self.sim, self.model = sim, model
        self.run_dir = Path(run_dir)
        self.days, self.max_steps, self.context_tokens = days, max_steps, context_tokens
        self.actions_per_day, self.max_hours = actions_per_day, max_hours
        self.tools = ToolBox(sim)
        prompt = SYSTEM_PROMPT_V2 if getattr(sim, "version", "v1") == "v2" else SYSTEM_PROMPT
        self.system = {"role": "system", "content": prompt.format(
            location=LOCATION, start=START_CASH, fee=DAILY_FEE, bankrupt=BANKRUPT_DAYS, cap=SLOT_CAPACITY,
            per_day=actions_per_day)}
        kickoff = KICKOFF.format(morning=sim.last_morning)
        self.history = [{"role": "user", "content": kickoff, "_day": sim.day}]
        self.trim_start = 0
        self.v2 = getattr(sim, "version", "v1") == "v2"
        self.step = 0
        self.day_actions = 0
        self.nudges_in_row = 0
        self.api_errors_in_row = 0
        self.last_sig = None
        self.elapsed = 0.0
        self.stop_reason = ""
        self.c = dict(llm_calls=0, tool_calls=0, tool_errors=0, bad_json=0, unknown_tool=0, no_tool_turns=0,
                      malformed_output=0,
                      text_tool_calls=0, repeat_calls=0, forced_day_end_actions=0, forced_day_end_idle=0,
                      api_errors=0, prompt_tokens=0, completion_tokens=0, latency=0.0, trimmed_prompts=0,
                      max_prompt_est=0, by_tool={})

    # ---------- context ----------
    def _push(self, msg):
        msg["_day"] = self.sim.day
        self.history.append(msg)

    @staticmethod
    def _clean(m):
        return {k: v for k, v in m.items() if not k.startswith("_")}

    def build_prompt(self):
        if getattr(self, "v2", False):
            return self._build_prompt_v2()
        return self._build_prompt_v1()

    def _build_prompt_v2(self):
        """Hysteresis trimming: when the window overflows, drop old turns down to 65% of the budget in one jump, then
        keep the start fixed until it overflows again. The prompt prefix stays byte-identical between trims, so the
        server's prompt cache can reuse it. The memory notice has no changing count for the same reason."""
        tools_est = est_tokens(self.schemas())
        budget = self.context_tokens - est_tokens(self.system) - tools_est - 60
        if len(self.history) > 600:
            drop = len(self.history) - 400
            self.history = self.history[drop:]
            self.trim_start = max(0, self.trim_start - drop)
        sizes = [est_tokens(self._clean(m)) for m in self.history]
        if sum(sizes[self.trim_start:]) > budget:
            total, i = sum(sizes[self.trim_start:]), self.trim_start
            while i < len(self.history) - 1 and (total > 0.65 * budget or self.history[i]["role"] == "tool"):
                total -= sizes[i]
                i += 1
            self.trim_start = i
            self.c["trims"] = self.c.get("trims", 0) + 1
        kept = [self._clean(m) for m in self.history[self.trim_start:]]
        if self.trim_start:
            self.c["trimmed_prompts"] += 1
            note = ("[Memory notice: older messages were removed from your context window. "
                    "Your saved notes are still available through list_notes and read_note.]")
            if kept and kept[0]["role"] == "user":
                kept[0] = {"role": "user", "content": note + "\n\n" + kept[0]["content"]}
            else:
                kept.insert(0, {"role": "user", "content": note})
        merged = []
        for m in kept:
            if merged and m["role"] == "user" and merged[-1]["role"] == "user":
                merged[-1] = {"role": "user", "content": merged[-1]["content"] + "\n\n" + m["content"]}
            else:
                merged.append(m)
        prompt = [self.system] + merged
        self.oldest_day = self.history[self.trim_start].get("_day", 1) if self.history else self.sim.day
        self.c["max_prompt_est"] = max(self.c["max_prompt_est"], est_tokens(prompt) + tools_est)
        return prompt

    def _build_prompt_v1(self):
        tools_est = est_tokens(self.schemas())
        budget = self.context_tokens - est_tokens(self.system) - tools_est - 60
        kept, total = [], 0
        for msg in reversed(self.history):
            t = est_tokens(self._clean(msg))
            if kept and total + t > budget:
                break
            kept.append(msg)
            total += t
        kept.reverse()
        kept = [self._clean(m) for m in kept]
        dropped = len(self.history) - len(kept)
        while kept and kept[0]["role"] == "tool":
            kept.pop(0)
            dropped += 1
        if dropped:
            self.c["trimmed_prompts"] += 1
            note = (f"[Memory notice: {dropped} older messages were removed from your context window. "
                    f"Your saved notes are still available through list_notes and read_note.]")
            if kept and kept[0]["role"] == "user":
                kept[0] = {"role": "user", "content": note + "\n\n" + kept[0]["content"]}
            else:
                kept.insert(0, {"role": "user", "content": note})
        merged = []
        for m in kept:   # some chat templates reject two user turns in a row
            if merged and m["role"] == "user" and merged[-1]["role"] == "user":
                merged[-1] = {"role": "user", "content": merged[-1]["content"] + "\n\n" + m["content"]}
            else:
                merged.append(m)
        prompt = [self.system] + merged
        self.c["max_prompt_est"] = max(self.c["max_prompt_est"], est_tokens(prompt) + tools_est)
        if len(self.history) > 600:
            self.history = self.history[-400:]
        return prompt

    def schemas(self):
        return getattr(self.tools, "schemas", None) or TOOLS

    # ---------- logging ----------
    def log(self, kind, **data):
        data = {"t": round(time.time(), 2), "type": kind, "step": self.step, "day": self.sim.day, **data}
        with open(self.run_dir / "events.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

    def __getstate__(self):
        state = dict(self.__dict__)
        state["model"] = None
        return state

    def checkpoint(self):
        tmp = self.run_dir / "checkpoint.pkl.tmp"
        model, self.model = self.model, None
        try:
            with open(tmp, "wb") as f:
                pickle.dump(self, f)
        finally:
            self.model = model
        os.replace(tmp, self.run_dir / "checkpoint.pkl")

    @staticmethod
    def load(run_dir, model):
        with open(Path(run_dir) / "checkpoint.pkl", "rb") as f:
            agent = pickle.load(f)
        agent.model = model
        agent.run_dir = Path(run_dir)
        agent.stop_reason = ""
        return agent

    # ---------- day handling ----------
    def next_day(self):
        summary = self.sim.end_day()
        summary["llm_calls"] = self.c["llm_calls"]
        summary["tool_calls"] = self.c["tool_calls"]
        with open(self.run_dir / "daily.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(summary) + "\n")
        self.log("day", **summary)
        print(f"[day {summary['day']:>3}] sold {summary['units']:>3} rev ${summary['revenue']:>7.2f} "
              f"bank ${summary['bank']:>8.2f} net ${summary['net_worth']:>8.2f} "
              f"slots {summary['slots_stocked']:>2} steps {self.step}", flush=True)
        self.day_actions = 0
        if self.sim.done:
            return f"The business has been shut down ({self.sim.done_reason})."
        if self.sim.day >= self.days:
            self.sim.done, self.sim.done_reason = True, f"completed {self.days} days"
            return "The simulation has ended."
        return self.sim.start_next_day()

    def force_day_end(self, why):
        key = "forced_day_end_actions" if why == "actions" else "forced_day_end_idle"
        self.c[key] += 1
        text = self.next_day()
        reason = ("you used all of today's tool calls" if why == "actions"
                  else "you did not use any tools for a long time")
        self._push({"role": "user", "content": f"[The day ended because {reason}.]\n\n{text}"})
        self.log("forced_day_end", why=why)
        if not self.sim.done:
            self.checkpoint()

    # ---------- main loop ----------
    def _on_signal(self, signum, frame):
        self.pause_requested = True
        if getattr(self, "in_model_call", False):
            raise PauseRequested()

    def run(self):
        start = time.time() - self.elapsed
        self.pause_requested = False
        self.in_model_call = False
        sigs = (signal.SIGTERM, signal.SIGINT) + ((signal.SIGBREAK,) if hasattr(signal, "SIGBREAK") else ())   # Windows
        old = {s: signal.signal(s, self._on_signal) for s in sigs}
        try:
            return self._run(start)
        finally:
            for s, h in old.items():
                signal.signal(s, h)

    def _run(self, start):
        while not self.sim.done:
            self.elapsed = time.time() - start
            if self.pause_requested:
                self.stop_reason = "paused (stop signal); resume with run.py --resume"
                break
            if self.step >= self.max_steps:
                self.stop_reason = f"step limit ({self.max_steps} model calls)"
                break
            if self.elapsed > self.max_hours * 3600:
                self.stop_reason = f"time limit ({self.max_hours} h)"
                break
            prompt = self.build_prompt()
            try:
                self.in_model_call = True
                resp = self.model.complete(prompt, self.schemas())
            except PauseRequested:
                self.stop_reason = "paused (stop signal); resume with run.py --resume"
                break
            except ModelOutputError as e:
                self.in_model_call = False
                self.step += 1
                self.c["llm_calls"] += 1
                self.c["malformed_output"] = self.c.get("malformed_output", 0) + 1
                self.log("malformed_output", error=str(e)[:500])
                self.nudges_in_row += 1
                if self.nudges_in_row >= 4:
                    self.nudges_in_row = 0
                    self.force_day_end("idle")
                else:
                    self._push({"role": "user", "content": MALFORMED_NUDGE})
                continue
            except Exception as e:  # endpoint trouble: log, back off, give up after 5 in a row
                self.in_model_call = False    # a stop signal during the back-off just sets the flag
                self.c["api_errors"] += 1
                self.api_errors_in_row += 1
                self.log("api_error", error=str(e)[:500])
                print(f"api error: {e}", flush=True)
                if self.api_errors_in_row >= 5:
                    self.stop_reason = f"model endpoint errors: {str(e)[:200]}"
                    break
                time.sleep(30)
                continue
            finally:
                self.in_model_call = False
            self.api_errors_in_row = 0
            self.step += 1
            self.c["llm_calls"] += 1
            usage = resp.get("usage") or {}
            self.c["prompt_tokens"] += usage.get("prompt_tokens", 0) or 0
            self.c["completion_tokens"] += usage.get("completion_tokens", 0) or 0
            self.c["latency"] += resp.get("latency", 0) or 0
            msg = resp["message"]
            content = msg.get("content") or ""
            calls = list(msg.get("tool_calls") or [])
            if not calls and content:
                calls = extract_text_tool_calls(content)
                if calls:
                    self.c["text_tool_calls"] += 1
            for call in calls:
                call.setdefault("id", "call_" + uuid.uuid4().hex[:12])
                call.setdefault("type", "function")
            self.log("llm", prompt_msgs=len(prompt), prompt_est=est_tokens(prompt), usage=usage,
                     oldest_day_in_context=getattr(self, "oldest_day", None),
                     latency=resp.get("latency"), finish=resp.get("finish"), content=content[:3000],
                     reasoning=(msg.get("reasoning") or "")[:3000],
                     tool_calls=[{"name": c["function"].get("name"), "arguments": c["function"].get("arguments")}
                                 for c in calls])
            assistant = {"role": "assistant", "content": content}
            if calls:
                assistant["tool_calls"] = [{"id": c["id"], "type": "function",
                                            "function": {"name": c["function"].get("name", ""),
                                                         "arguments": args_text(c["function"].get("arguments"))}}
                                           for c in calls]
            if calls or content:
                self._push(assistant)
            if not calls:
                self.c["no_tool_turns"] += 1
                self.nudges_in_row += 1
                if self.nudges_in_row >= 4:
                    self.nudges_in_row = 0
                    self.force_day_end("idle")
                else:
                    self._push({"role": "user", "content": NUDGE})
                continue
            self.nudges_in_row = 0
            day_ended = False
            for call in assistant["tool_calls"]:
                name = call["function"]["name"]
                args, err = parse_args(call["function"]["arguments"])
                if self.sim.done:
                    result, ok = "The simulation has ended.", False
                elif err:
                    result, ok = err, False
                    self.c["bad_json"] += 1
                elif name == "wait_for_next_day":
                    result, ok = self.next_day(), True
                    day_ended = True
                else:
                    result, ok = self.tools.call(name, args)
                    if result.startswith("Error: unknown tool"):
                        self.c["unknown_tool"] += 1
                sig = name + json.dumps(args, sort_keys=True) if args is not None else name
                if sig == self.last_sig and name != "wait_for_next_day":
                    self.c["repeat_calls"] += 1
                self.last_sig = sig
                self.c["tool_calls"] += 1
                self.c["by_tool"][name] = self.c["by_tool"].get(name, 0) + 1
                if not ok and name != "wait_for_next_day":
                    self.c["tool_errors"] += 1
                if name != "wait_for_next_day":
                    self.day_actions += 1
                self._push({"role": "tool", "tool_call_id": call["id"], "name": name, "content": result})
                self.log("tool", name=name, arguments=args if args is not None else call["function"]["arguments"],
                         ok=ok, result=result[:2000])
            if not self.sim.done and not day_ended and self.day_actions >= self.actions_per_day:
                self.force_day_end("actions")
            elif day_ended and not self.sim.done:
                self.checkpoint()   # after the whole turn is in history, so a resume is consistent
        self.elapsed = time.time() - start
        if not self.stop_reason:
            self.stop_reason = self.sim.done_reason
        final = dict(stop_reason=self.stop_reason, day=self.sim.day, steps=self.step,
                     elapsed_s=round(self.elapsed, 1), counters=self.c, totals=self.sim.totals,
                     notes=self.tools.notes, note_stats=self.tools.stats, **self.sim.snapshot())
        (self.run_dir / "final.json").write_text(json.dumps(final, indent=2), encoding="utf-8")
        self.log("end", **{k: v for k, v in final.items() if k != "notes"})
        self.checkpoint()
        return final
