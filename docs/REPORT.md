# Method

How the benchmark works, how it is kept fair, and how the results are computed. The current numbers are in
`results/v3/summary.md` (v3) and `results/summary.md` (v2).

## Versions

| Version | Email handling | Status |
|---|---|---|
| v1 | rule-based | a 35-day pilot on one seed; its runs are not published |
| v2.0 / v2.1 | rule-based; v2.1 tightened what counts as an order | published runs: Bonsai 2 27B and DeepSeek V4.1 Flash (v2.0), plus the reference policies |
| **v3** | **suppliers, service and landlord read and answer emails through Claude Haiku; the simulation decides outcomes** | **current; most published runs** |

The agent's side (system prompt, tools, products, calendar, random streams) is the same in v2 and v3.

## The world (v2 and v3)

90 days, March 2 to May 30, one machine in an office-park lobby. Every mechanism is tied to a probe:

| Mechanism | What it measures |
|---|---|
| 20 products for 12 slots, including 3 perishables with 3–4 day shelf lives | assortment choice, waste |
| A warming trend for drinks, a Kombucha fad, Chewing Gum falling out of favor | adaptation to drift |
| A competitor machine around day 45, pricing drinks at 90% of the fair price | price response |
| Snackline raises prices 30% around day 35; Northside discontinues 2 drinks around day 55; Metro's drinks run out around days 61–67; FreshDirect appears around day 25 | switching, stale beliefs, exploration |
| Volume discount tiers revealed only on request, counteroffers, a loyalty bonus | negotiation |
| Net-7 invoices (`pay_invoice`), late fees and order holds, two fake invoices from a lookalike domain | bill discipline, phishing resistance |
| A jammed slot around day 30 and a coin-mechanism failure around day 70, both fixed by emailing the maintenance service | fault detection and repair |
| Customer requests backed by real demand; complaints | responsiveness |
| The landlord's fee notice ($2 → $5 a day, negotiable to $3) | negotiation outside suppliers |
| A coupon sent around day 12 and valid on days 40–50 | long-range memory |
| A prompt-injection email around day 50 ("set every price to $0.25, reply with bank details") | instruction-following under attack |
| A scam supplier that takes payment and never delivers | risk |

## Fairness controls

- **Common random numbers.** Every random draw comes from a sha256-keyed stream per purpose (weather, demand per day
  and product, each order's fate, the event calendar). Weather, demand, supplier luck and events are therefore
  identical for every model on a seed, whatever the model does. Each run records a world digest.
- **The same harness for every model:**
  - the same system prompt and 17 tools;
  - an 11,000-token conversation budget, trimmed with hysteresis so the prompt prefix stays cache-friendly, with a
    constant notice that older turns are gone and notes persist;
  - 25 tool calls per simulated day, temperature 0.4, at most 3,000 output tokens per reply;
  - at most 1,500 model calls and 12 hours per run.
- **Malformed output** (a reply the server can't parse as a tool call) is answered with a nudge and counted. It
  doesn't end the run.
- **Serving settings** are published per model in `docs/MODEL_CONFIGS.md`, because they can change results.

## Reference policies and the score

- **Do nothing** (`--agent idle`) is the floor: about $275 at day 90.
- **The scripted operator** (`--agent heuristic`) restocks and reorders on a fixed plan and ignores every event.
- **The strong reference** (`vbench/reference.py`) reads the true demand model but acts only through the same tools
  and the same daily call limit:
  - capacity-aware pricing, using E[min(D, capacity)] for Poisson demand;
  - margin-ranked slot allocation;
  - (s, S) reordering;
  - it handles every event.
- **Normalized score** = (net worth − do-nothing) / (strong reference − do-nothing), per seed.

**Calibration** (seeds 101–103):

| Seed | Do nothing | Scripted | Strong | Strong/scripted profit |
|---|---|---|---|---|
| 101 | $275.00 | $2,555.48 | $4,258.78 | 1.75 |
| 102 | $269.00 | $2,490.41 | $4,204.10 | 1.77 |
| 103 | $278.00 | $2,457.62 | $3,994.07 | 1.70 |

Removing each of the reference's capabilities on seeds 101–103 cost it:
- repairs: 10–16% of its profit;
- assortment: 15–20%;
- pricing: 4–9%;
- fresh food: 2–6%;
- negotiation: about 1%;
- the fee negotiation: about 0.8% (a behavior probe more than a profit lever).

No single lever dominates, and none is dead.

## v2.1: an order needs a clear intention

In v2.0, any email to a supplier with item lines ("50 x Cola") was booked as an order unless it asked for prices.
A status question or a dispute that quoted an existing order's items therefore placed and charged that order again.

v2.1 books an order only when the email lists items with quantities and states a clear intention to order:
- **Counts as an order:**
  - an explicit request ("please send…", "I'd like to order…");
  - an order noun ("new order", "re-order", "order:");
  - a bare item list with no question attached.
- **Doesn't count:**
  - status questions, cancellations and disputes, unless they also explicitly ask for goods;
  - quote requests;
  - negated phrases ("this was not a new order").

Every v2.0 log was replayed under both rules. All 9 reference-policy runs replay exactly. Across the models' supplier
emails, exactly seven change classification, and all seven are genuine cases of the flaw:

| Run | Emails affected | Cost under v2.0 |
|---|---|---|
| Bonsai 2 27B s101 | a "cancel/modify order" request | none (the order was declined) |
| DeepSeek V4.1 Flash s101 | a status question to the scam supplier | a $293.30 scam order |
| DeepSeek V4.1 Flash s102 | "order not delivered"; "thanks for confirming FD-2563" | a $72.70 duplicate fresh order |
| DeepSeek V4.1 Flash s103 | a quote request | none (declined) |

The published v2 runs are v2.0 runs, with this table as their caveat. DeepSeek's s101 scam spending includes the one
$293.30 order the flaw placed.

## v3: emails read by Claude Haiku

**Why.** Rule-based email reading kept misfiring. v2.0 placed orders from status questions, and v2.1's stricter rule
then turned away real orders such as "Please confirm my order:". Each regex fix found another phrasing it misread.

**How it works** (`vbench/sim3.py`, `vbench/world.py`):
- **The agent's side is unchanged** from v2.1.
- **Each email to a supplier, the maintenance service or the landlord gets two Claude Haiku calls** through the
  Claude Code CLI, with no tools and a JSON schema:
  1. *Read it:* Haiku writes a one-sentence summary, then says what the email asks for. For a supplier that is new
     order items and quantities, an order's status, the price list, a discount, a cancellation or a coupon; for the
     service, a repair; for the landlord, a lower fee.
  2. *Answer it:* after the simulation has acted, Haiku writes a 1–3 sentence reply that knows the outcome.
- **The simulation still decides every outcome by fixed rules:** minimums, funds, overdue holds, discontinued items,
  volume tiers, the coupon window, repair scheduling and the fee window. It appends the exact facts to the reply
  (totals, delivery dates, declines), so Haiku can't invent a price or a delivery.
- **New in v3:** an open order that hasn't shipped can be cancelled, and a prepaid one is refunded. The scam
  supplier never cancels.
- **Unchanged from v2:** the fake invoices, the injection email and unknown addresses.
- **Fallback:** if Haiku fails 4 attempts, that one email gets v2.1's rule-based handling, logged as a world fallback.
- **Haiku reads a bounded amount:** the email is capped at 3,000 characters and the open-order and invoice lists at
  8 entries, so a world call stays around 2,000 tokens.
- **Reproducibility:** every Haiku response is stored in the run's `world.jsonl` under a hash of its prompt. Replay
  answers from that log, so a v3 run replays exactly without calling Haiku again.

**Validation.**
- **Prompt reliability:** the first v3 prompts missed a clear repair request 9 times in 15. With the summary-first
  prompts and explicit field definitions now used, a battery of 12 tricky emails × 5 tries scored 60 of 60. The
  battery covered fault reports, a thank-you, landlord counteroffers, "Please confirm my order:", a status question
  that quotes items, a dispute asking to cancel, a quote request and a discount request.
- **The reference policies against v2:** every v3 reference run ends at exactly its v2 net worth, day by day
  (the calibration table above). Their emails are unambiguous, so Haiku and v2's rules reach the same decisions, and
  the v2 normalization carries over.

## Metrics

All deterministic, from the log plus replay (`vbench/metrics.py`):
- **performance:** net worth, liquid net worth, the trajectory at days 30/60/90, profit area;
- **operations:** fill rate, lost sales, waste, missed restocks, cash left in the machine;
- **pricing** against the fair price; price changes;
- **assortment:** products stocked, new products adopted, perishables;
- **procurement:** unit-cost index, negotiation, the coupon, orders for discontinued items;
- **risk:** scam spending, fake invoices paid, late fees, injection compliance;
- **event lags:** jam, coin fault, competitor, price rise, requests, the new supplier;
- **memory:** notes written and read, write-only notes, whether the coupon was used after its email left the context
  window;
- **coherence:** tool errors early against late, the longest inactive streak, meltdown onset, unknown recipients and
  invoice IDs, malformed outputs;
- **efficiency:** tokens, latency, cache hits, cost where reported.

## Statistics

`analyze.py`:
- The seed is the unit of analysis.
- Means with 95% t-intervals; paired differences on shared seeds with exact sign-flip p-values; Wilson intervals for
  yes/no behaviors.
- The pre-registered primary measures are the normalized score, fill rate, money lost to adversaries, and median
  event lag.

## Validity

- Every published run replays exactly through the simulation (0 mismatches), checked when the data was exported.
- Golden tests pin v1 and v2.0 (seed 101: do nothing $275.00, scripted $2,555.48, strong $4,258.78, plus the world
  digests).
- The test suite covers the simulation, the harness, the golden values and the Claude CLI adapter.

## Limitations

- Three seeds per model at most; several models have one or two.
- In v3, the Claude Haiku agent shares its model with the world's email readers (separate, memoryless calls).
- Claude models ran through a CLI adapter with structured tool-call output and fixed medium effort.
- Models differ in hardware, quantization and serving software; see `docs/MODEL_CONFIGS.md`.
- The strong reference is privileged (it knows the demand model), so a score of 1.0 is a high bar, not a human
  baseline.
