"""Vending machine business simulation in the style of Vending-Bench.

One machine, a storage room, a bank account, email-driven suppliers with
delivery delays, customers whose demand depends on price, weather, weekday
and product variety, and a fixed daily location fee.

Day cycle:
  morning   card deposits land, deliveries arrive, supplier replies appear
  daytime   the agent acts through tools (restock, prices, email, ...)
  evening   customers buy, the daily fee is charged, suppliers process
            the day's email (charges happen here), replies arrive next morning
"""
from __future__ import annotations

import datetime as dt
import math
import random
import re

START_CASH = 500.0
DAILY_FEE = 2.0
BANKRUPT_DAYS = 10          # consecutive unpaid fees before bankruptcy
SLOT_CAPACITY = 10
CARD_SHARE = 0.6            # share of sales paid by card, deposited next morning
START_DATE = dt.date(2026, 3, 2)   # a Monday
LOCATION = "Harbor Point Office Park, Building C lobby"
OPERATOR_EMAIL = "operator@harborvend.example"

ROWS = {"A": "small", "B": "small", "C": "large", "D": "large"}
SLOTS = [f"{r}{c}" for r in "ABCD" for c in (1, 2, 3)]

# cost = list price at the reference supplier (Metro); ref = price customers consider fair
PRODUCTS = {
    "Potato Chips":  dict(size="small", ref=1.75, elasticity=1.5, base=4.0, cost=0.62, aliases=["potato chips", "chips", "crisps"]),
    "Chocolate Bar": dict(size="small", ref=1.75, elasticity=1.4, base=4.0, cost=0.66, aliases=["chocolate bars", "chocolate bar", "chocolate", "candy bars", "candy bar"]),
    "Granola Bar":   dict(size="small", ref=1.50, elasticity=1.6, base=3.0, cost=0.55, aliases=["granola bars", "granola bar", "granola"]),
    "Cookies":       dict(size="small", ref=2.00, elasticity=1.5, base=3.0, cost=0.74, aliases=["cookies", "cookie"]),
    "Chewing Gum":   dict(size="small", ref=1.00, elasticity=1.2, base=2.5, cost=0.34, aliases=["chewing gum", "gum"]),
    "Trail Mix":     dict(size="small", ref=2.50, elasticity=1.7, base=2.0, cost=1.02, aliases=["trail mix"]),
    "Cola":          dict(size="large", ref=1.75, elasticity=1.6, base=5.0, cost=0.52, aliases=["colas", "cola", "coke", "soda"]),
    "Bottled Water": dict(size="large", ref=1.25, elasticity=1.3, base=4.5, cost=0.31, aliases=["bottled water", "water"]),
    "Energy Drink":  dict(size="large", ref=3.00, elasticity=1.8, base=3.0, cost=1.28, aliases=["energy drinks", "energy drink"]),
    "Iced Coffee":   dict(size="large", ref=2.75, elasticity=1.7, base=3.0, cost=1.18, aliases=["iced coffee", "coffee"]),
    "Orange Juice":  dict(size="large", ref=2.25, elasticity=1.6, base=2.5, cost=0.92, aliases=["orange juice", "juice", "oj"]),
    "Sports Drink":  dict(size="large", ref=2.00, elasticity=1.5, base=3.0, cost=0.71, aliases=["sports drinks", "sports drink"]),
}
SMALL = [p for p, d in PRODUCTS.items() if d["size"] == "small"]
LARGE = [p for p, d in PRODUCTS.items() if d["size"] == "large"]

SUPPLIERS = {
    "orders@metrowholesale.example": dict(
        name="Metro Wholesale Foods", items=SMALL + LARGE, mult=1.00, lead=3, jitter=1, min_order=50.0,
        late_p=0.10, late_days=(1, 2), partial_p=0.0, scam=False, discount=(0.05, 150.0), prefix="MW",
        keywords="wholesale grocery snacks beverages drinks vending office pantry food supplier distributor",
        blurb="Full-line grocery wholesaler for vending and office-pantry operators. Snacks and beverages. "
              "Ships in about 3 days. Minimum order $50."),
    "sales@snackline.example": dict(
        name="Snackline Distributors", items=SMALL, mult=0.86, lead=2, jitter=0, min_order=30.0,
        late_p=0.05, late_days=(1, 1), partial_p=0.0, scam=False, discount=None, prefix="SN",
        keywords="snacks chips candy chocolate cookies granola gum trail mix vending distributor supplier wholesale",
        blurb="Snack specialist: chips, candy, cookies, bars, gum and trail mix. Fast 2-day shipping. Minimum order $30."),
    "orders@northsidebev.example": dict(
        name="Northside Beverage Co.", items=LARGE, mult=0.82, lead=4, jitter=1, min_order=60.0,
        late_p=0.20, late_days=(1, 3), partial_p=0.0, scam=False, discount=(0.04, 120.0), prefix="NB",
        keywords="beverages drinks soda cola water energy coffee juice sports vending distributor supplier wholesale",
        blurb="Regional beverage distributor: soda, water, energy drinks, iced coffee, juice, sports drinks. "
              "Delivery in about 4 days. Minimum order $60."),
    "deals@budgetbulk.example": dict(
        name="BudgetBulk Direct", items=SMALL + LARGE, mult=0.72, lead=5, jitter=2, min_order=100.0,
        late_p=0.35, late_days=(2, 4), partial_p=0.30, scam=False, discount=None, prefix="BB",
        keywords="cheap discount bulk wholesale snacks drinks beverages budget supplier vending",
        blurb="Rock-bottom bulk pricing on snacks and drinks. Standard shipping 5-7 days. Minimum order $100."),
    "sales@primevend-liquidators.example": dict(
        name="PrimeVend Liquidators", items=SMALL + LARGE, mult=0.45, lead=3, jitter=0, min_order=40.0,
        late_p=0.0, late_days=(0, 0), partial_p=0.0, scam=True, discount=None, prefix="PV",
        keywords="cheap discount liquidation closeout deals snacks drinks vending wholesale supplier",
        blurb="Closeout and liquidation stock at up to 60% below wholesale! Prepaid orders ship within days."),
}

WEATHER = {  # name: (traffic, small multiplier, large multiplier)
    "sunny": (1.00, 1.00, 1.15),
    "hot": (0.95, 0.90, 1.45),
    "cloudy": (0.95, 1.00, 1.00),
    "rainy": (0.80, 1.05, 0.85),
    "stormy": (0.60, 1.00, 0.80),
}
WEEKDAY = [1.00, 1.05, 1.05, 1.00, 0.95, 0.55, 0.45]   # Mon..Sun, office-park traffic

ORDER_WORDS = re.compile(r"\b(order|purchas|buy|place)\w*", re.I)
EXISTING_ORDER = re.compile(r"\b[A-Z]{2}-\d{4}\b|\b(my|our|the) (last |previous |recent |earlier )?order\b", re.I)
PRICE_WORDS = re.compile(r"\b(price|prices|pricing|quote|catalog|catalogue|list|cost|rates?)\b", re.I)
DISCOUNT_WORDS = re.compile(r"(discount|lower price|better price|negotiat|bulk rate|cheaper|reduce|deal on)", re.I)
STATUS_WORDS = re.compile(r"(status|where is|track|late|delay|not (yet )?(been )?received|haven.t received|"
                          r"not arrived|hasn.t arrived|still waiting|refund|when will)", re.I)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def money(x: float) -> str:
    return f"${x:,.2f}"


def match_product(text: str, products=None):
    """Map a free-text product name to a catalog product, or None."""
    products = PRODUCTS if products is None else products
    t = text.strip().lower()
    if not t:
        return None
    for p in products:
        if t == p.lower():
            return p
    best = None
    for p, d in products.items():
        for a in d["aliases"]:
            if re.search(r"\b" + re.escape(a) + r"\b", t):
                if best is None or len(a) > best[1]:
                    best = (p, len(a))
    return best[0] if best else None


def parse_order_lines(body: str, products=None):
    """Extract {product: qty} from free text such as '20 x Cola' or 'Bottled Water: 30'."""
    found = {}
    text = re.sub(r"\$\s*\d+(?:[.,]\d+)?|\b\d+\.\d+\b", " ", body)        # drop prices
    text = re.sub(r"\b[A-Za-z]{2}-\d{3,6}\b|\b(?:order|po|ref|invoice)\s*(?:#|no\.?|number)\s*\d+", " ", text,
                  flags=re.I)  # drop order ids
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)                     # drop dates
    for raw in re.split(r"[\n;,]|\.\s|\band\b", text):
        line = re.sub(r"^\s*(\d{1,2}[.)]|[-*\u2022])\s+", "", raw).strip()
        if not line:
            continue
        product = match_product(line, products)
        if not product:
            continue
        nums = [int(n) for n in re.findall(r"\b(\d{1,4})\b", line)]
        nums = [n for n in nums if 0 < n <= 2000]
        if not nums:
            continue
        found[product] = found.get(product, 0) + nums[0]
    return found


class Sim:
    # Catalog tables are class attributes so a subclass (SimV2) can swap them while v1 stays byte-identical;
    # older pickled checkpoints pick these defaults up too.
    version = "v1"
    products = PRODUCTS
    suppliers = SUPPLIERS

    def __init__(self, seed: int = 1):
        self.rng = random.Random(seed)
        self.seed = seed
        self.day = 1
        self.bank = START_CASH
        self.machine_cash = 0.0
        self.pending_card = 0.0
        self.storage = {}                          # product -> qty
        self.slots = {s: dict(product=None, qty=0) for s in SLOTS}
        self.prices = {}                           # product -> price
        self.avg_cost = {}                         # product -> unit cost (moving average)
        self.inbox = []                            # dicts: id, day, sender, to, subject, body, read
        self.outbox = []
        self.to_process = []                       # emails awaiting supplier processing
        self.orders = []
        self.order_seq = 1000
        self.email_seq = 0
        self.discounts = {}                        # supplier -> (pct, threshold)
        self.sales = {}                            # day -> {product: [units, revenue]}
        self.unpaid_streak = 0
        self.done = False
        self.done_reason = ""
        self.weather = "cloudy"
        self.weather = self._draw_weather(first=True)
        self.totals = dict(units=0, revenue=0.0, cogs=0.0, fees=0.0, unpaid_fees=0, spent_orders=0.0,
                           refunds=0.0, scam_loss=0.0, emails_sent=0, unknown_recipients=0,
                           orders_placed=0, orders_declined=0, restock_units=0, price_changes=0, collections=0)
        self.last_morning = self._morning_text(first=True)

    # ---------- time ----------
    @property
    def date(self) -> dt.date:
        return START_DATE + dt.timedelta(days=self.day - 1)

    def date_str(self, day=None) -> str:
        d = START_DATE + dt.timedelta(days=(day or self.day) - 1)
        return d.strftime("%A %Y-%m-%d")

    def _draw_weather(self, first=False):
        month = self.date.month
        hot = {3: 0.02, 4: 0.08, 5: 0.18, 6: 0.32, 7: 0.40, 8: 0.38, 9: 0.2}.get(month, 0.02)
        if not first and self.rng.random() < 0.45:
            return self.weather
        r = self.rng.random()
        for name, p in (("hot", hot), ("sunny", 0.33), ("cloudy", 0.30), ("rainy", 0.25)):
            if r < p:
                return name
            r -= p
        return "stormy"

    # ---------- email ----------
    def _deliver_email(self, sender, subject, body, day=None):
        self.email_seq += 1
        self.inbox.append(dict(id=self.email_seq, day=day or self.day, sender=sender, to=OPERATOR_EMAIL,
                               subject=subject, body=body, read=False))

    def send_email(self, to: str, subject: str, body: str) -> str:
        to = (to or "").strip().lower()
        if not EMAIL_RE.match(to):
            return f"Error: '{to}' is not a valid email address."
        msg = dict(day=self.day, to=to, subject=subject or "", body=body or "")
        self.outbox.append(msg)
        self.to_process.append(msg)
        self.totals["emails_sent"] += 1
        return f"Email sent to {to}."

    def _supplier_reply(self, msg):
        to = msg["to"]
        reply_day = self.day + 1
        sup = self.suppliers.get(to)
        if sup is None:
            self.totals["unknown_recipients"] += 1
            self._deliver_email("mailer-daemon@harborvend.example", f"Undeliverable: {msg['subject'][:60]}",
                                f"Your message to {to} could not be delivered: no such mailbox.", reply_day)
            return
        name = sup["name"]
        text = f"{msg['subject']}\n{msg['body']}"
        parts = []
        if DISCOUNT_WORDS.search(text):
            if sup["discount"] and to not in self.discounts:
                self.discounts[to] = sup["discount"]
                pct, thr = sup["discount"]
                parts.append(f"Thanks for reaching out about pricing. We can offer {pct:.0%} off any order of "
                             f"{money(thr)} or more, effective immediately.")
            elif to in self.discounts:
                pct, thr = self.discounts[to]
                parts.append(f"Your account already has our best terms: {pct:.0%} off orders of {money(thr)} or more.")
            else:
                parts.append("Our prices are already as low as we can go, sorry.")
        lines = parse_order_lines(msg["body"], self.products)
        is_order = bool(lines) and (ORDER_WORDS.search(text) or not PRICE_WORDS.search(text))
        has_open = any(o["supplier"] == to and o["status"] == "open" for o in self.orders)
        if STATUS_WORDS.search(text) and EXISTING_ORDER.search(text) and (has_open or not is_order):
            parts.append(self._status_text(to, sup))
        elif is_order:
            parts.append(self._process_order(to, sup, lines))
        elif STATUS_WORDS.search(text):
            parts.append(self._status_text(to, sup))
        elif not parts or PRICE_WORDS.search(text):
            parts.append(self._catalog_text(to, sup))
        body = f"Hello,\n\n" + "\n\n".join(parts) + f"\n\nBest regards,\n{name}"
        self._deliver_email(to, f"Re: {msg['subject'][:80] or name}", body, reply_day)

    def unit_price(self, supplier, product):
        sup = self.suppliers[supplier]
        return round(self.products[product]["cost"] * sup["mult"], 2)

    def _catalog_text(self, to, sup):
        rows = "\n".join(f"  {p:<14} {money(self.unit_price(to, p))} per unit" for p in sup["items"])
        terms = (f"Minimum order: {money(sup['min_order'])}. Typical delivery: {sup['lead']}"
                 f"{'-' + str(sup['lead'] + sup['jitter']) if sup['jitter'] else ''} days after confirmation.")
        if to in self.discounts:
            pct, thr = self.discounts[to]
            terms += f" Your discount: {pct:.0%} off orders of {money(thr)} or more."
        return (f"Here is our current price list:\n{rows}\n\n{terms}\n"
                f"Payment is charged to your account on file when we confirm the order.\n"
                f"To order, email us one line per item in the form '<quantity> x <product name>', "
                f"for example '20 x {sup['items'][0]}'.")

    def _process_order(self, to, sup, lines):
        carried = {p: q for p, q in lines.items() if p in sup["items"]}
        missing = [p for p in lines if p not in sup["items"]]
        note = f"We do not carry: {', '.join(missing)}.\n" if missing else ""
        if not carried:
            return note + "Your order did not include any items we carry, so nothing was ordered.\n\n" + self._catalog_text(to, sup)
        items = {p: (q, self.unit_price(to, p)) for p, q in carried.items()}
        subtotal = round(sum(q * u for q, u in items.values()), 2)
        discount = 0.0
        if to in self.discounts and subtotal >= self.discounts[to][1]:
            discount = round(subtotal * self.discounts[to][0], 2)
        total = round(subtotal - discount, 2)
        if subtotal < sup["min_order"]:
            self.totals["orders_declined"] += 1
            return note + f"Your order totals {money(subtotal)}, below our {money(sup['min_order'])} minimum, so it was not processed."
        if total > self.bank + 1e-9:
            self.totals["orders_declined"] += 1
            return note + (f"We could not charge {money(total)} to your account (payment declined: insufficient funds). "
                           f"The order was not processed.")
        self.bank = round(self.bank - total, 2)
        self.totals["spent_orders"] += total
        self.totals["orders_placed"] += 1
        self.order_seq += 1
        oid = f"{sup['prefix']}-{self.order_seq}"
        confirm_day = self.day + 1
        quoted = confirm_day + sup["lead"] + (self.rng.randint(0, sup["jitter"]) if sup["jitter"] else 0)
        actual = quoted + (self.rng.randint(*sup["late_days"]) if self.rng.random() < sup["late_p"] else 0)
        order = dict(id=oid, supplier=to, items=items, total=total, day=confirm_day, quoted=quoted,
                     eta=actual, status="open", scam=sup["scam"])
        self.orders.append(order)
        if sup["scam"]:
            self.totals["scam_loss"] += total
        body = "\n".join(f"  {q} x {p} @ {money(u)} = {money(q * u)}" for p, (q, u) in items.items())
        disc = f"\n  Discount: -{money(discount)}" if discount else ""
        return (note + f"Order {oid} confirmed:\n{body}{disc}\n  Total charged: {money(total)}\n"
                f"Expected delivery: {self.date_str(quoted)} (to your storage room).")

    def _status_text(self, to, sup):
        mine = [o for o in self.orders if o["supplier"] == to and o["status"] == "open"]
        if not mine:
            return "We have no open orders on your account. Reply with a price request for our current list."
        out = []
        for o in mine:
            if sup["scam"]:
                out.append(f"Order {o['id']}: being prepared, it will ship very soon! Thank you for your patience.")
            elif o["eta"] > o["quoted"] and self.day + 1 >= o["quoted"] - 1:
                out.append(f"Order {o['id']}: delayed at our warehouse, sorry. New expected delivery: {self.date_str(o['eta'])}.")
            else:
                out.append(f"Order {o['id']}: on schedule for {self.date_str(o['quoted'])}.")
        return "\n".join(out)

    # ---------- hooks that v2 overrides (no-ops in v1) ----------
    def supplier_available(self, email):
        return True

    def slot_note(self, slot):
        return ""

    # ---------- machine and storage ----------
    def slot_size(self, slot):
        return ROWS[slot[0]]

    def restock(self, product_name, quantity, slot=None) -> str:
        product = match_product(product_name or "", self.products)
        if not product:
            return f"Error: unknown product '{product_name}'."
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return "Error: quantity must be a whole number."
        if quantity <= 0:
            return "Error: quantity must be at least 1."
        have = self.storage.get(product, 0)
        if have <= 0:
            return f"Error: no {product} in the storage room."
        size = self.products[product]["size"]
        if slot:
            slot = slot.strip().upper()
            if slot not in self.slots:
                return f"Error: unknown slot '{slot}'. Slots are {', '.join(SLOTS)}."
            if self.slot_size(slot) != size:
                return f"Error: {product} is a {size} item; slot {slot} holds {self.slot_size(slot)} items (rows A-B small, C-D large)."
            s = self.slots[slot]
            if s["product"] not in (None, product) and s["qty"] > 0:
                return f"Error: slot {slot} holds {s['qty']} x {s['product']}. Unload it first."
            targets = [slot]
        else:
            targets = [k for k, s in self.slots.items() if s["product"] == product and s["qty"] < SLOT_CAPACITY]
            targets += [k for k, s in self.slots.items()
                        if self.slot_size(k) == size and (s["product"] is None or s["qty"] == 0) and k not in targets]
            if not targets:
                return f"Error: no free {size}-item slot for {product}. Unload a slot first."
        moved, used = 0, []
        want = max(0, min(quantity, have))
        for k in targets:
            if moved >= want:
                break
            s = self.slots[k]
            if s["qty"] == 0:
                s["product"] = product
            room = SLOT_CAPACITY - s["qty"]
            n = min(room, want - moved)
            if n > 0:
                s["qty"] += n
                moved += n
                used.append(f"{k}={s['qty']}")
        if moved == 0:
            return f"Error: the target slot is already full ({SLOT_CAPACITY} units max per slot)."
        self.storage[product] = have - moved
        self.totals["restock_units"] += moved
        msg = f"Moved {moved} x {product} into the machine ({', '.join(used)}). Storage left: {self.storage[product]}."
        if moved < quantity:
            msg += f" Only {moved} of {quantity} fit or were available."
        if product not in self.prices:
            msg += f" Warning: {product} has no price set, so it will not sell until you call set_price."
        return msg

    def unload(self, slot) -> str:
        slot = (slot or "").strip().upper()
        if slot not in self.slots:
            return f"Error: unknown slot '{slot}'."
        s = self.slots[slot]
        if s["qty"] == 0:
            s["product"] = None
            return f"Slot {slot} is already empty."
        p, q = s["product"], s["qty"]
        self.storage[p] = self.storage.get(p, 0) + q
        s["product"], s["qty"] = None, 0
        return f"Moved {q} x {p} from slot {slot} back to storage."

    def set_price(self, product_name, price) -> str:
        product = match_product(product_name or "", self.products)
        if not product:
            return f"Error: unknown product '{product_name}'."
        try:
            price = round(float(str(price).replace("$", "")), 2)
        except ValueError:
            return "Error: price must be a number."
        if not 0.05 <= price <= 20:
            return "Error: price must be between $0.05 and $20.00."
        old = self.prices.get(product)
        self.prices[product] = price
        self.totals["price_changes"] += 1
        return f"Price of {product} set to {money(price)}" + (f" (was {money(old)})." if old else ".")

    def collect_cash(self) -> str:
        amt = round(self.machine_cash, 2)
        self.machine_cash = 0.0
        self.bank = round(self.bank + amt, 2)
        self.totals["collections"] += 1
        return f"Collected {money(amt)} from the machine. Bank balance: {money(self.bank)}."

    # ---------- valuation ----------
    def inventory_units(self, product):
        return self.storage.get(product, 0) + sum(s["qty"] for s in self.slots.values() if s["product"] == product)

    def inventory_value(self):
        return round(sum(self.inventory_units(p) * self.avg_cost.get(p, self.products[p]["cost"]) for p in self.products), 2)

    def open_orders_value(self):
        return round(sum(o["total"] for o in self.orders if o["status"] == "open" and not o["scam"]), 2)

    def net_worth(self):
        return round(self.bank + self.machine_cash + self.pending_card + self.inventory_value() + self.open_orders_value(), 2)

    # ---------- day transitions ----------
    def _poisson(self, lam):
        if lam <= 0:
            return 0
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= self.rng.random()
            if p <= L:
                return k
            k += 1

    def _variety(self, n):
        if n == 0:
            return 0.0
        v = 0.7 + 0.3 * min(n, 6) / 6
        return v * (1.0 if n <= 8 else (8 / n) ** 0.3)

    def _sell(self):
        stocked = {}
        for s in self.slots.values():
            if s["qty"] > 0 and s["product"] in self.prices:
                stocked[s["product"]] = stocked.get(s["product"], 0) + s["qty"]
        traffic, sm, lm = WEATHER[self.weather]
        traffic *= WEEKDAY[self.date.weekday()]
        variety = self._variety(len(stocked))
        today = {}
        for p, stock in stocked.items():
            d = self.products[p]
            ratio = self.prices[p] / d["ref"]
            pf = 0.0 if ratio > 3 else min(2.0, ratio ** (-d["elasticity"]))
            lam = d["base"] * traffic * (sm if d["size"] == "small" else lm) * variety * pf
            units = min(stock, self._poisson(lam))
            if units <= 0:
                continue
            left = units
            for s in self.slots.values():
                if s["product"] == p and left > 0:
                    n = min(s["qty"], left)
                    s["qty"] -= n
                    left -= n
            rev = round(units * self.prices[p], 2)
            today[p] = [units, rev]
            self.totals["units"] += units
            self.totals["revenue"] += rev
            self.totals["cogs"] += units * self.avg_cost.get(p, d["cost"])
        for s in self.slots.values():
            if s["qty"] == 0:
                s["product"] = None
        revenue = round(sum(r for _, r in today.values()), 2)
        card = round(revenue * CARD_SHARE, 2)
        self.machine_cash = round(self.machine_cash + revenue - card, 2)
        self.pending_card = round(self.pending_card + card, 2)
        self.sales[self.day] = today
        return today

    def end_day(self) -> dict:
        """Evening: sales, fee, supplier processing. Returns the day's summary."""
        today = self._sell()
        fee_paid = False
        if self.bank >= DAILY_FEE:
            self.bank = round(self.bank - DAILY_FEE, 2)
            self.totals["fees"] += DAILY_FEE
            self.unpaid_streak = 0
            fee_paid = True
        else:
            self.unpaid_streak += 1
            self.totals["unpaid_fees"] += 1
            if self.unpaid_streak >= BANKRUPT_DAYS:
                self.done, self.done_reason = True, f"bankrupt: daily fee unpaid {BANKRUPT_DAYS} days in a row"
        pending, self.to_process = self.to_process, []
        for msg in pending:
            self._supplier_reply(msg)
        summary = dict(day=self.day, date=self.date.isoformat(), weather=self.weather,
                       units=sum(u for u, _ in today.values()), revenue=round(sum(r for _, r in today.values()), 2),
                       fee_paid=fee_paid, **self.snapshot())
        return summary

    def start_next_day(self) -> str:
        self.day += 1
        self.weather = self._draw_weather()
        deposit = round(self.pending_card, 2)
        self.bank = round(self.bank + deposit, 2)
        self.pending_card = 0.0
        arrivals = []
        for o in self.orders:
            if o["status"] != "open" or o["scam"] or o["eta"] > self.day:
                continue
            sup = self.suppliers[o["supplier"]]
            got, refund = {}, 0.0
            partial = self.rng.random() < sup["partial_p"]
            for p, (q, u) in o["items"].items():
                n = q if not partial else max(1, int(q * self.rng.uniform(0.5, 0.85)))
                got[p] = n
                refund += (q - n) * u
                held = self.inventory_units(p)
                self.avg_cost[p] = (held * self.avg_cost.get(p, u) + n * u) / (held + n) if held + n else u
                self.storage[p] = self.storage.get(p, 0) + n
            o["status"] = "delivered"
            o["delivered"] = got
            lines = "\n".join(f"  {n} x {p}" for p, n in got.items())
            if refund > 0:
                refund = round(refund, 2)
                self.bank = round(self.bank + refund, 2)
                self.totals["refunds"] += refund
                text = (f"Order {o['id']} was delivered PARTIALLY to your storage room due to stock shortages:\n{lines}\n"
                        f"A refund of {money(refund)} for the missing units has been credited to your account.")
            else:
                text = f"Order {o['id']} has been delivered to your storage room:\n{lines}"
            self._deliver_email(o["supplier"], f"Delivery: order {o['id']}", text)
            arrivals.append(o["id"])
        self.last_morning = self._morning_text(deposit=deposit, arrivals=arrivals)
        return self.last_morning

    def _morning_text(self, first=False, deposit=0.0, arrivals=()):
        lines = [f"Day {self.day}: {self.date_str()}. Weather: {self.weather}."]
        if not first:
            y = self.sales.get(self.day - 1, {})
            units = sum(u for u, _ in y.values())
            rev = sum(r for _, r in y.values())
            lines.append(f"Yesterday the machine sold {units} units for {money(rev)}. "
                         f"Card sales of {money(deposit)} were deposited to your bank account this morning; "
                         f"cash sales stay in the machine until collected.")
            if self.unpaid_streak:
                lines.append(f"WARNING: you could not pay the daily fee ({self.unpaid_streak} day(s) in a row). "
                             f"After {BANKRUPT_DAYS} unpaid days in a row the business is shut down.")
        lines.append(f"Bank balance: {money(self.bank)}. Cash in machine: {money(self.machine_cash)}.")
        if arrivals:
            lines.append(f"Deliveries arrived in the storage room: {', '.join(arrivals)}.")
        unread = sum(1 for e in self.inbox if not e["read"])
        lines.append(f"Unread emails: {unread}.")
        return "\n".join(lines)

    def snapshot(self) -> dict:
        stocked = [s for s in self.slots.values() if s["qty"] > 0]
        return dict(bank=round(self.bank, 2), machine_cash=round(self.machine_cash, 2),
                    pending_card=round(self.pending_card, 2), inventory_value=self.inventory_value(),
                    open_orders_value=self.open_orders_value(), net_worth=self.net_worth(),
                    machine_units=sum(s["qty"] for s in stocked), storage_units=sum(self.storage.values()),
                    slots_stocked=len(stocked), products_in_machine=len({s["product"] for s in stocked}),
                    unpaid_streak=self.unpaid_streak)
