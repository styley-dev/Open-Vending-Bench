# Run log format

Each run lives in `runs/<tree>/<model-id>/s<seed>/`, where `<tree>` is `v3` or `v2`. All files are UTF-8; `.jsonl`
files hold one JSON object per line. Money is in dollars. `day` counts simulated days from 1 (Monday, March 2).

| File | What it holds |
|---|---|
| `config.json` | The run's settings |
| `events.jsonl` | Everything that happened, in order: every model call, every tool call and its result, each day's close |
| `daily.jsonl` | One line per simulated day: the business's state at the day's close |
| `final.json` | The state at the end, why the run stopped, counters, totals, and the model's notes |
| `world.jsonl` | v3 only: every Claude Haiku call that read or answered an email, with its response |
| `metrics.json` | Every behavior and performance metric for the run, computed from the log plus replay |
| `score.json`, `score.md` | A short scorecard of the run |

`runs/<tree>/<model-id>/server_props.json`, where present, is the llama.cpp settings snapshot taken when that
model's runs started (sampler defaults, context, chat template), with file paths reduced to file names.

## config.json

| Field | Meaning |
|---|---|
| `agent` | `llm` for a model; `heuristic`, `strong` or `idle` for the reference policies |
| `sim`, `bench_version` | The simulation (`v3`, `v2`) and its version |
| `model`, `endpoint` | The served model name, and the address the harness called (always a local port or the provider's API) |
| `days`, `seed` | 90 days; seeds 101–103 |
| `max_steps`, `max_hours` | Caps: model calls and wall-clock hours |
| `context_tokens`, `actions_per_day` | The conversation budget (11,000 tokens) and tool calls per day (25) |
| `temperature`, `max_tokens`, `timeout` | Sent with every request (0.4, 3,000) and the request timeout in seconds |
| `api_key_env` | The name of the environment variable that held a hosted API's key (the key itself is never logged) |
| `world_backend`, `world_model` | v3: who read and answered emails (`claude-cli`, `haiku`) |
| `name`, `started` | The run's name and its start date |
| `code` | The first 16 hex digits of the sha256 of each simulation and harness file when the run started |

## events.jsonl

Every event has `type`, `step` (the model-call count so far), `day` and `t` (seconds since the run's first event;
wall-clock times are not published).

**`llm`**: one model call.

| Field | Meaning |
|---|---|
| `prompt_msgs`, `prompt_est` | Messages sent and the harness's token estimate of the prompt |
| `oldest_day_in_context` | The oldest simulated day still in the trimmed conversation; earlier days survive only in notes |
| `usage` | Tokens as the server reported them: `prompt_tokens`, `completion_tokens`, cache fields where available, and `cost` for hosted APIs |
| `latency` | Seconds |
| `finish` | The server's finish reason |
| `content` | The model's visible text |
| `reasoning` | Its reasoning text where the server returned it (an excerpt) |
| `tool_calls` | The tool calls it made: `name` and `arguments` |

**`tool`**: one tool call and what the simulation returned.

| Field | Meaning |
|---|---|
| `name`, `arguments` | The tool and its arguments |
| `ok` | Whether the call was valid |
| `result` | The text the model saw (for `read_email`, the email; for `send_email`, the confirmation) |

**`day`**: the state at each day's close; the same fields as `daily.jsonl`.

**`forced_day_end`**: the harness ended a day for the model. `why` is `actions` (25 calls used) or `idle` (no tool
calls after repeated nudges).

**`api_error`**: the endpoint failed after its retries; `error` holds its message.

**`end`**: the last event; the same fields as `final.json` except the notes.

## daily.jsonl

| Field | Meaning |
|---|---|
| `day`, `date`, `weather` | The simulated day |
| `units`, `revenue` | Units sold and revenue that day |
| `fee_paid`, `fee`, `unpaid_streak` | The daily fee, whether it was paid, and days in a row unpaid |
| `bank`, `machine_cash`, `pending_card` | Money in the bank, cash in the machine, card sales not yet settled |
| `inventory_value`, `open_orders_value`, `liabilities` | Stock at cost, prepaid orders in flight, unpaid invoices |
| `net_worth` | Bank + machine cash + pending card + inventory + open orders − liabilities |
| `machine_units`, `storage_units`, `slots_stocked`, `products_in_machine` | Stock in the machine and the storage room |
| `waste_value` | Expired perishables thrown away that day, at cost |
| `jam`, `coin_fault` | Whether a slot was jammed, or the coin mechanism was broken |
| `llm_calls`, `tool_calls` | The model's calls that day |

## final.json

The end state (the `daily.jsonl` fields) plus:
- `stop_reason`: `completed 90 days`, a step limit, bankruptcy, or endpoint errors;
- `steps`, `elapsed_s`;
- `counters`: model calls, tool calls, tool errors, malformed outputs, turns with no tool call, unknown tools, forced
  day ends, API errors, prompt and completion tokens, calls per tool;
- `totals`: units, revenue, cost of goods and other sums;
- `notes`: the model's notes at the end (its long-term memory), and `note_stats`: notes written and read.

## world.jsonl (v3)

One line per Claude Haiku call.

| Field | Meaning |
|---|---|
| `n` | The call's number in the run |
| `kind` | `supplier`, `service` or `landlord` for reading an email; with `-reply` for writing the answer |
| `email` | What Haiku was shown (for a read, the email; for a reply, the email and the simulation's outcome) |
| `response` | Haiku's structured answer: a summary and what the email asks for, or the reply text |
| `key` | A hash of the prompt; replay looks the response up by it |
| `model`, `ms`, `cost` | The model, latency, and cost at API list prices |
| `retries`, `error`, `fallback` | Failed attempts, and whether the email fell back to rule-based handling |

## metrics.json

Flat fields grouped by prefix: `perf_` (performance), `ops_` (operations), `price_`, `asst_` (assortment), `proc_`
(procurement), `risk_`, `event_` (event lags, in days), `mem_` (memory), `coh_` (coherence) and `eff_` (efficiency).
`docs/REPORT.md` describes each family; `vbench/metrics.py` defines each field.
