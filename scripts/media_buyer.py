#!/usr/bin/env python3
"""Weekly Meta Ads decisions from an Ads Manager export.

Reads files on this computer only. It never connects to Meta and never changes an ad.
Python 3.9+, no packages. The limits below are explained in rules/rules-of-thumb.md.
"""
import argparse, csv, datetime as dt, io, json, math, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "my-business"

MIN_DAYS = 7              # full days before any verdict
LOSS_CHANCE = 0.05        # pause only if bad luck is this unlikely at break-even
WIN_CHANCE = 0.10         # winner only if good luck is this unlikely at target
WIN_RESULTS = 10          # and with at least this many results
SHIFT = 0.20              # week over week change that counts as fatigue
RAISE = 0.20              # most we add to a budget in one step
FATIGUE_VIEWS = 1000      # impressions needed in both weeks
LEARNING_RESULTS = 50     # Meta: about 50 results in the week after the last significant edit
MAX_DECISIONS = 5
NO_CENTS = {"JPY", "KRW", "VND", "CLP", "ISK", "HUF", "TWD", "IDR", "COP", "CRC", "PYG"}

COLUMNS = {
    "start": ["reporting starts", "date start", "day"],
    "end": ["reporting ends", "date stop", "day"],
    "campaign": ["campaign name", "campaign"],
    "adset": ["ad set name", "ad set", "adset name"],
    "ad": ["ad name", "ad", "ads"],
    "status": ["ad delivery", "delivery status", "delivery", "ad set delivery", "campaign delivery"],
    "spend": ["amount spent", "spend", "cost"],
    "impressions": ["impressions"],
    "reach": ["reach"],
    "frequency": ["frequency"],
    "clicks": ["link clicks", "clicks (link)"],
    "results": ["results"],
    "result_type": ["result indicator", "result type"],
    "purchases": ["purchases", "website purchases"],
    "leads": ["leads", "website leads", "leads (form)", "on-facebook leads"],
    "budget": ["ad set budget"],
    "budget_type": ["ad set budget type"],
    "attribution": ["attribution setting"],
}
OFF = r"inactive|paused|completed|archived|deleted|rejected|not[ _]delivering|\boff\b"
NOT_YET = r"review|scheduled|processing|preparing|pending"


class Problem(Exception):
    """Something the owner or the agent has to fix. Shown without a traceback."""


# ---------- small helpers ----------

def clean(text, limit=90):
    """Names come from outside: keep them on one line and harmless in a table."""
    text = re.sub(r"[\x00-\x1f\x7f|`<>\[\]]+", " ", str(text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 3] + "..."


def number(raw, whole=False, euro=False):
    """'1,234.50', '1.234,50', '12,5' and '$40' all work. Empty means None.

    whole: a count, so 1.200 is 1200. euro: the file writes 1.200,50, so a lone comma is a decimal.
    """
    if raw is None:
        return None
    s = str(raw).strip()
    if re.fullmatch(r"-?\d+(\.\d+)?[eE][+-]?\d+", s):  # xlsx writes very small numbers this way
        return float(s)
    s = re.sub(r"[^\d,.\-]", "", s)
    if not re.search(r"\d", s):
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+", s) and (whole or not euro or s.count(",") > 1):
        s = s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s) and (whole or euro or s.count(".") > 1):
        s = s.replace(".", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def read_dates(pairs, today, day_first):
    """Turn (start, end) texts into dates. All rows must fit one date format."""
    pairs = [(str(a or "").strip(), str(b or "").strip()) for a, b in pairs]
    pairs = [x for x in pairs if x[0] and x[1]]
    if pairs and all(re.fullmatch(r"\d{5}(\.\d+)?", t) for x in pairs for t in x):  # date cells inside xlsx
        day = lambda t: dt.date(1899, 12, 30) + dt.timedelta(days=int(float(t)))
        return min(day(a) for a, _ in pairs), max(day(b) for _, b in pairs)
    fits = []
    slashes = ["%d/%m/%Y"] if day_first else ["%m/%d/%Y", "%d/%m/%Y"]
    for form in ["%Y-%m-%d", "%d.%m.%Y", *slashes]:
        day = lambda t: dt.datetime.strptime(t[:10] if form == "%Y-%m-%d" else t, form).date()
        try:
            first, last = min(day(a) for a, _ in pairs), max(day(b) for _, b in pairs)
        except ValueError:
            continue
        if first <= last <= today:
            fits.append((first, last))
    if len(set(fits)) == 1:
        return fits[0]
    if fits:
        raise Problem("The dates can be read two ways (day first or month first). Ask the owner which days the report covers. "
                      "If the day comes first, add --day-first. If not, export with a date range that has a day above 12.")
    raise Problem("The dates can't be read or lie in the future. Keep the Reporting starts and Reporting ends columns.")


def money(x, cur):
    if x is None:
        return "unknown"
    return f"{x:,.0f} {cur}" if cur in NO_CENTS else f"{x:,.2f} {cur}"


def poisson_at_most(k, mean):
    """Chance of k results or fewer when `mean` were expected."""
    if mean <= 0:
        return 1.0
    return min(1.0, math.fsum(math.exp(i * math.log(mean) - mean - math.lgamma(i + 1)) for i in range(int(k) + 1)))


def poisson_at_least(k, mean):
    return 1.0 if k <= 0 else max(0.0, 1 - poisson_at_most(k - 1, mean))


# ---------- the owner's profile ----------

def load_profile(path):
    path = Path(path)
    if not path.exists():
        raise Problem(f"No business profile at {path}. Run the business-setup skill first.")
    try:
        p = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise Problem(f"{path.name} is not valid JSON: {e}")
    cur = str(p.get("currency", "")).upper().strip()
    if not re.fullmatch(r"[A-Z]{3}", cur):
        raise Problem("currency must be a 3-letter code such as USD or EUR.")
    goal = p.get("goal")
    if goal not in ("sales", "leads"):
        raise Problem('goal must be "sales" or "leads".')

    def need(key, top=None):
        v = p.get(key)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 or (top and v > top):
            raise Problem(f"{key} must be a number above 0" + (f" and up to {top}." if top else "."))
        return float(v)

    worth = need("order_value") * need("profit_before_ads_percent", 100) / 100
    if goal == "leads":
        worth *= need("lead_to_customer_percent", 100) / 100
    weekly = need("weekly_budget")
    target, note = p.get("target_cost_per_result"), None
    if target in (None, "", 0):
        target, note = worth, "No target was given, so break-even is used as the target. At that cost you earn nothing."
    else:
        target = need("target_cost_per_result")
    if target > worth + 1e-9:
        raise Problem(f"The target {money(target, cur)} is above break-even {money(worth, cur)}. Every result would lose money.")
    return {**p, "currency": cur, "goal": goal, "breakeven": worth, "target": target, "weekly_budget": weekly, "note": note}


# ---------- reading the export ----------

def xlsx_rows(path):
    tag = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    out = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        shared = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(tag + "si"):
                shared.append("".join(t.text or "" for t in si.iter(tag + "t")))
        for sheet in sorted(n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)):
            out = []
            for row in ET.fromstring(z.read(sheet)).iter(tag + "row"):
                cells = {}
                for pos, c in enumerate(row.findall(tag + "c")):
                    ref, col = re.match(r"[A-Z]+", c.get("r", "")), pos
                    if ref:
                        col = 0
                        for ch in ref.group():
                            col = col * 26 + ord(ch) - 64
                        col -= 1
                    if c.get("t") == "inlineStr":
                        val = "".join(t.text or "" for t in c.iter(tag + "t"))
                    else:
                        v = c.find(tag + "v")
                        val = (v.text or "") if v is not None else ""
                        if c.get("t") == "s" and val:
                            val = shared[int(val)]
                    cells[col] = val
                if cells:
                    out.append([cells.get(i, "") for i in range(max(cells) + 1)])
            if any("spent" in str(x).lower() for r in out[:10] for x in r):
                break
    return out


def csv_rows(path):
    raw = Path(path).read_bytes()
    text = None
    for enc in (("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252")):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    if text is None:
        raise Problem("The file's text can't be read. Export it again as .csv or .xlsx.")
    head = text.split("\n", 1)[0]
    sep = max(",;\t", key=head.count)
    return list(csv.reader(io.StringIO(text), delimiter=sep)), sep == ";"


def read_export(path, extra_map):
    path = Path(path)
    if not path.exists():
        raise Problem(f"File not found: {path}")
    try:
        rows, euro = (xlsx_rows(path), False) if path.suffix.lower() == ".xlsx" else csv_rows(path)
    except OSError as e:
        raise Problem(f"The file can't be opened: {e.strerror}")
    except (zipfile.BadZipFile, ET.ParseError, KeyError, IndexError):
        raise Problem("The xlsx file is damaged or is not a real xlsx. Export it again.")
    start = next((i for i, r in enumerate(rows[:10]) if sum(bool(str(c).strip()) for c in r) >= 3), None)
    if start is None:
        raise Problem("The file is empty.")
    heads = [str(h).strip() for h in rows[start]]
    plain = [re.sub(r"\s*\([A-Za-z]{3}\)\s*$", "", h).lower().strip() for h in heads]
    cols = {}
    for key, options in COLUMNS.items():
        if key in extra_map:
            hit = [i for i, h in enumerate(heads) if h.lower() == extra_map[key].lower()]
            if not hit:
                raise Problem(f'--map {key}: no column called "{extra_map[key]}". Columns: {", ".join(heads)}')
            cols[key] = hit[0]
            continue
        for o in options:
            if o in plain:
                cols[key] = plain.index(o)
                break
    missing = [k for k in ("start", "end", "ad", "spend") if k not in cols]
    if missing:
        raise Problem("Missing: " + ", ".join(missing) + ". The report must be at ad level. Columns found: "
                      + ", ".join(heads) + '. If a column has another name, add --map key="Column name".')
    code = re.search(r"\(([A-Za-z]{3})\)\s*$", heads[cols["spend"]])
    data = []
    for r in rows[start + 1:]:
        row = {k: (r[cols[k]] if k in cols and cols[k] < len(r) else None) for k in COLUMNS}
        # the totals row has no ad name, or is called Total
        if clean(row["ad"]) and not re.fullmatch(r"totals?|results from \d+ ads?", clean(row["ad"]).lower()):
            data.append(row)
    if not data:
        raise Problem("No ads in the file. Export the report at ad level.")
    return data, cols, code.group(1).upper() if code else None, euro


def collect(path, profile, extra_map, today, day_first=False):
    data, cols, cur, euro = read_export(path, extra_map)
    coins = profile["currency"] in NO_CENTS
    warnings = []
    if cur and cur != profile["currency"]:
        raise Problem(f"The file is in {cur} but the profile says {profile['currency']}. Fix one of them first.")
    if not cur:
        warnings.append(f"The file doesn't show its currency. Check that it is {profile['currency']}.")
    goal_col, want = ("purchases", "purchase") if profile["goal"] == "sales" else ("leads", "lead")
    if goal_col not in cols and "results" not in cols:
        raise Problem(f'The file has no "{goal_col}" and no "results" column. Add it and export again.')
    if goal_col not in cols and "result_type" not in cols:
        warnings.append(f"The file doesn't say what Results are. Check in Ads Manager that they are {goal_col}.")

    first, last = read_dates([(r["start"], r["end"]) for r in data], today, day_first)
    full_last = last
    if last >= today:
        full_last = today - dt.timedelta(days=1)
        warnings.append("The file includes today, which is not finished. Better: export full days only.")
    days = max(0, (full_last - first).days + 1)
    if len({r["attribution"] for r in data if r["attribution"]}) > 1:
        warnings.append("Ad sets use different attribution settings, so don't compare their costs directly.")
    if "adset" not in cols or "campaign" not in cols:
        warnings.append("The file has no campaign or ad set names, so ads with the same name are counted together.")
    seen = [tuple(str(r[k]) for k in ("campaign", "adset", "ad", "start")) for r in data]
    if len(set(seen)) < len(seen):
        warnings.append("Some ads appear twice for the same days and were added up. Export without breakdowns such as age or placement.")

    ads = {}
    for r in data:
        key = tuple(clean(r[k], 200) for k in ("campaign", "adset", "ad"))
        a = ads.setdefault(key, {"campaign": key[0], "adset": key[1], "ad": key[2], "status": "", "spend": 0.0,
                                 "impressions": 0.0, "clicks": None, "results": 0.0, "frequency": None,
                                 "budget": None, "budget_type": "", "other": "", "rows": 0})
        a["rows"] += 1
        a["status"] = clean(r["status"]).lower() or a["status"]
        a["spend"] += number(r["spend"], coins, euro) or 0
        views = number(r["impressions"], True) or 0
        a["impressions"] += views
        clicks = number(r["clicks"], True)
        if clicks is not None:
            a["clicks"] = (a["clicks"] or 0) + clicks
        if goal_col in cols:
            a["results"] += number(r[goal_col], True) or 0
        else:
            kind = str(r["result_type"] or "").strip().lower()
            if kind and want not in kind:
                a["other"] = clean(kind)
            else:
                a["results"] += number(r["results"], True) or 0
        reach = number(r["reach"], True)
        a["frequency"] = views / reach if reach else number(r["frequency"])
        a["budget"] = number(r["budget"], coins, euro)
        a["budget_type"] = clean(r["budget_type"]).lower()
    for a in ads.values():
        if a["rows"] > 1:
            a["frequency"] = None  # people can't be added up across days
        a["ctr"] = a["clicks"] / a["impressions"] if a["clicks"] is not None and a["impressions"] else None
        a["cost"] = a["spend"] / a["results"] if a["results"] else None
    return {"first": first, "last": last, "days": days, "ads": list(ads.values()), "warnings": warnings}


# ---------- decisions ----------

def judge(a, p, days, old):
    """One ad, one verdict, one reason in plain words."""
    cur, be, target = p["currency"], p["breakeven"], p["target"]
    word = "sale" if p["goal"] == "sales" else "lead"
    k, spend = int(round(a["results"])), a["spend"]
    if re.search(OFF, a["status"]):
        return "OFF", "Not running now."
    if re.search(NOT_YET, a["status"]):
        return "WAIT", f"Its status is \"{a['status']}\", so it isn't running yet."
    if a["other"]:
        return "CHECK TRACKING", f"Its results are counted as \"{a['other']}\", not as {word}s."
    if days < MIN_DAYS:
        return "WAIT", f"Only {days} full days. We judge after {MIN_DAYS}."
    if "learning" in a["status"] and "limited" not in a["status"]:
        return "WAIT", "Still in Meta's learning phase. Leave it alone."
    if spend <= 0:
        return "WAIT", "It spent nothing. Look at its delivery status in Ads Manager."
    cost = f"{k} {word}{'' if k == 1 else 's'} at {money(a['cost'], cur)} each" if k else f"no {word}s"
    bad_luck = poisson_at_most(k, spend / be)
    if bad_luck <= LOSS_CHANCE and (k == 0 or a["cost"] > be):
        return "PAUSE", (f"Spent {money(spend, cur)}, {cost}. You break even at {money(be, cur)}. "
                         f"Chance that this is only bad luck: about {max(bad_luck * 100, 0.1):.1f}%.")
    if (old and k and old["results"] and min(a["impressions"], old["impressions"]) >= FATIGUE_VIEWS
            and a["frequency"] and old["frequency"] and a["ctr"] is not None and old["ctr"]
            and a["frequency"] >= old["frequency"] * (1 + SHIFT) and a["ctr"] <= old["ctr"] * (1 - SHIFT)
            and a["cost"] > old["cost"]):
        return "REFRESH", (f"People see it more often ({old['frequency']:.1f} to {a['frequency']:.1f} times), click less "
                           f"({old['ctr'] * 100:.2f}% to {a['ctr'] * 100:.2f}%) and a {word} costs more "
                           f"({money(old['cost'], cur)} to {money(a['cost'], cur)}).")
    if k >= WIN_RESULTS and a["cost"] <= target and poisson_at_least(k, spend / target) <= WIN_CHANCE:
        return "WINNER", f"{cost}, clearly under your target of {money(target, cur)}."
    if k and a["cost"] <= be:
        tail = "" if a["cost"] <= target else f" Above your target of {money(target, cur)}, but it still earns."
        return "KEEP", f"{cost}. Break-even is {money(be, cur)}.{tail}"
    return "WATCH", f"Spent {money(spend, cur)}, {cost}. Not enough data to tell a bad ad from bad luck."


def decide_week(now, before, p, store_orders=None):
    cur, be, target, days = p["currency"], p["breakeven"], p["target"], now["days"]
    word = "sales" if p["goal"] == "sales" else "leads"
    name_of = lambda a: (a["campaign"], a["adset"], a["ad"])
    old = {name_of(a): a for a in before["ads"]} if before else {}
    warnings = list(now["warnings"])
    if before and before["last"] >= now["first"]:
        raise Problem("The two files overlap in dates. The --previous file must end before the new one starts.")
    if before and before["days"] != days:
        warnings.append("The two files cover a different number of days, so the fatigue check was skipped.")
        old = {}
    elif before and (now["first"] - before["last"]).days > 7:
        warnings.append("The older file is not from the week before, so the fatigue check was skipped.")
        old = {}
    elif before and not any(a["frequency"] for a in now["ads"]):
        warnings.append("The file has no reach per ad for the whole week, so the fatigue check was skipped. Export without a daily breakdown.")
    for a in now["ads"]:
        a["verdict"], a["why"] = judge(a, p, days, old.get(name_of(a)))
    live = [a for a in now["ads"] if a["verdict"] != "OFF"]
    spend, results = sum(a["spend"] for a in now["ads"]), sum(a["results"] for a in now["ads"])
    done = {"now": now, "warnings": warnings, "spend": spend, "results": results}
    todo = []

    def add(do, what, key, cash, why, step):
        todo.append({"do": do, "what": what, "key": key and list(key), "money": cash, "why": why, "step": step})

    broken = None
    if days >= MIN_DAYS and not results and poisson_at_most(0, spend / be) <= LOSS_CHANCE:
        broken = f"{money(spend, cur)} spent and not one of your {word} recorded in the whole account."
    elif store_orders is not None and results > store_orders:
        broken = f"Meta counts {results:.0f} {word}, your own records show {store_orders} in total from all sources."
    if broken:
        for a in live:
            if a["verdict"] != "WAIT":
                a["verdict"], a["why"] = "CHECK TRACKING", "Numbers can't be trusted until tracking is checked."
        add("CHECK TRACKING", "the whole account", None, spend, broken, "Run the tracking-check skill. Change nothing else this week.")
        return {**done, "todo": todo}

    rest = [a for a in live if a["verdict"] != "PAUSE" and a["spend"] > 0]
    for a in live:
        if a["verdict"] == "CHECK TRACKING":
            add("CHECK TRACKING", a["ad"], name_of(a), a["spend"], a["why"], "Check which event this ad set is optimized for.")
        elif a["verdict"] == "PAUSE":
            add("PAUSE", a["ad"], name_of(a), a["spend"], a["why"], "Turn this one ad off in Ads Manager." if rest
                else "Every running ad loses money. Prepare new ads first, then turn this one off.")
        elif a["verdict"] == "REFRESH":
            add("REFRESH", a["ad"], name_of(a), a["spend"], a["why"],
                "Make 3 really different new ads with the ad-creative skill. Keep this one until they run.")
        elif a["verdict"] == "WINNER":
            add("NEW VERSIONS", a["ad"], name_of(a), a["spend"], a["why"],
                "Keep it running. Make 3 new ads from the same idea with a different scene, person or hook.")

    sets = {}
    for a in live:
        sets.setdefault((a["campaign"], a["adset"]), []).append(a)
    # What the account may spend in a week as it is set now. Pausing one ad doesn't lower this:
    # Meta gives its money to the other ads in the ad set.
    daily_total = sum(g[0]["budget"] or 0 for g in sets.values() if "daily" in g[0]["budget_type"])
    room = p["weekly_budget"] - max(spend * 7 / days if days else 0, daily_total * 7)
    for (camp, name), group in sets.items():
        s, k = sum(a["spend"] for a in group), sum(a["results"] for a in group)
        if any(a["verdict"] in ("WAIT", "CHECK TRACKING", "REFRESH") for a in group if a["spend"] > 0):
            continue
        if k < WIN_RESULTS or s / k > target or poisson_at_least(k, s / target) > WIN_CHANCE:
            continue
        b = group[0]["budget"]
        daily = bool(b) and "daily" in group[0]["budget_type"]
        extra = min(b * RAISE, room / 7) if daily else 0
        if room <= 0 or (daily and extra < b * 0.05):
            warnings.append(f'Ad set "{clean(name)}" earns well, but there is no room in your weekly budget of {money(p["weekly_budget"], cur)}.')
            continue
        if daily:
            room -= extra * 7
            step = (f"Change its daily budget from {money(b, cur)} to {money(b + extra, cur)}. "
                    f"That is about {money(extra * 7, cur)} more a week.")
        else:
            step = ("The file doesn't show a daily budget for this ad set. Read it in Ads Manager first, on the ad set or on its campaign. "
                    f"Raise it by at most 20%, and by at most {money(room / 7, cur)} a day.")
        add("RAISE", name, (camp, name, None), s, f"{k:.0f} {word} at {money(s / k, cur)} each, your target is {money(target, cur)}.", step)

    order = ["CHECK TRACKING", "PAUSE", "RAISE", "REFRESH", "NEW VERSIONS"]
    todo.sort(key=lambda t: (order.index(t["do"]), -t["money"]))
    if len(todo) > MAX_DECISIONS:
        warnings.append(f"{len(todo) - MAX_DECISIONS} smaller decisions were left for next week. Fewer changes are easier to judge.")
    fit = max(1, math.floor(p["weekly_budget"] / (target * LEARNING_RESULTS)))
    running = sum(any(a["spend"] > 0 for a in g) for g in sets.values())
    if running > fit:
        warnings.append(f"{running} ad sets share this budget. By Meta's formula it can feed about {fit}. Think about merging.")
    return {**done, "todo": todo[:MAX_DECISIONS]}


def report(res, p, stamp):
    cur, now = p["currency"], res["now"]
    word = "Sales" if p["goal"] == "sales" else "Leads"
    cost = money(res["spend"] / res["results"], cur) if res["results"] else "none yet"
    out = [f"# Week {now['first']} to {now['last']}", "",
           f"Spent {money(res['spend'], cur)}. {word} by Meta's count: {res['results']:.0f}. Cost of one: {cost}. "
           f"Target: {money(p['target'], cur)}. Break-even: {money(p['breakeven'], cur)}.", "", "## Your decisions", ""]
    if not res["todo"]:
        out += ["Nothing to change this week. Leaving ads alone is a decision too.", ""]
    for i, t in enumerate(res["todo"], 1):
        t["id"] = f"{stamp}-{i}"
        out += [f"**{i}. {t['do']}: {clean(t['what'])}** (id {t['id']})", "", t["why"], "", f"If yes: {t['step']}", ""]
    out += ["## All ads", "", f"| Ad | Spent | {word} | Cost of one | Verdict | Why |", "|---|---|---|---|---|---|"]
    for a in sorted(now["ads"], key=lambda a: -a["spend"]):
        each = money(a["cost"], cur) if a["cost"] else "none"
        out.append(f"| {clean(a['ad'], 60)} | {money(a['spend'], cur)} | {a['results']:.0f} | {each} | {a['verdict']} | {a['why']} |")
    notes = res["warnings"] + ([p["note"]] if p["note"] else []) + [
        "Meta's count is not your bank account. Compare it with your own orders.",
        "Pause, winner and budget limits are our rules of thumb, not Meta's. See rules/rules-of-thumb.md.",
        "Nothing was changed. You press the buttons in Ads Manager."]
    return "\n".join(out + ["", "## Keep in mind", ""] + [f"- {n}" for n in notes]) + "\n"


# ---------- commands ----------

def cmd_profile(p, _):
    cur, one = p["currency"], "sale" if p["goal"] == "sales" else "lead"
    print(f"Break-even: {money(p['breakeven'], cur)} per {one}\nTarget: {money(p['target'], cur)} per {one}")
    if p["goal"] == "sales":
        print(f"Break-even ROAS: {p['order_value'] / p['breakeven']:.2f}")
    print(f"Weekly budget: {money(p['weekly_budget'], cur)}, about {p['weekly_budget'] / p['target']:.0f} {one}s at target")
    if p["note"]:
        print(p["note"])


def cmd_plan(p, _):
    cur, per_ad = p["currency"], 3 * p["breakeven"]
    fit = p["weekly_budget"] / (p["target"] * LEARNING_RESULTS)
    ads = p["weekly_budget"] / per_ad
    print(f"Meta's formula, weekly budget / (cost per result x 50): {fit:.2f} ad sets")
    print(f"Use {max(1, math.floor(fit))} ad set{'s' if fit >= 2 else ''}. Daily budget in total: {money(p['weekly_budget'] / 7, cur)}")
    if fit < 1:
        print(f"At your target, leaving the learning phase in one week takes about {money(p['target'] * LEARNING_RESULTS, cur)} a week. "
              "This budget is smaller, so results will be uneven. Start with one ad set and judge after more days.")
    print(f"A fair test of one ad costs up to {money(per_ad, cur)} (3 times break-even, our rule of thumb).")
    if ads < 2:
        print(f"Start with 2 really different ads. The budget needs about {math.ceil(14 / ads)} days to test both fairly.")
    else:
        print(f"Start with {min(6, math.floor(ads))} really different ads.")


def cmd_week(p, a):
    maps = {}
    for m in a.map or []:
        k, _, v = m.partition("=")
        if k not in COLUMNS or not v:
            raise Problem(f"--map needs key=Column name. Keys: {', '.join(COLUMNS)}")
        maps[k] = v.strip().strip('"')
    try:
        today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    except ValueError:
        raise Problem("--today must look like 2026-12-15.")
    now = collect(a.file, p, maps, today, a.day_first)
    before = collect(a.previous, p, maps, today, a.day_first) if a.previous else None
    if not before:
        now["warnings"].append("No file for the week before, so the fatigue check was skipped.")
    res = decide_week(now, before, p, a.store_orders)
    stamp = base = now["last"].strftime("%Y%m%d")
    answered = {i.rsplit("-", 1)[0] for i in read_journal(a.out)}
    n = 1
    while stamp in answered:  # keep the report the owner already answered
        n += 1
        stamp = f"{base}_{n}"
    text = report(res, p, stamp)
    folder = Path(a.out) / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stamp}.md").write_text(text, encoding="utf-8")
    keep = ("campaign", "adset", "ad", "spend", "results", "cost", "verdict")
    (folder / f"{stamp}.json").write_text(json.dumps(
        {"first": str(now["first"]), "last": str(now["last"]), "currency": p["currency"], "decisions": res["todo"],
         "ads": [{k: x[k] for k in keep} for x in now["ads"]]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(text)
    print(f"Saved: {folder / (stamp + '.md')}")


def load_reports(out):
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((Path(out) / "reports").glob("*.json"))}


def read_journal(out):
    f = Path(out) / "journal.csv"
    if not f.exists():
        return {}
    with f.open(encoding="utf-8", newline="") as h:
        return {r["id"]: r for r in csv.DictReader(h)}  # the last answer counts


def cmd_decide(_, a):
    rep = load_reports(a.out).get(a.id.rsplit("-", 1)[0])
    hit = next((d for d in rep["decisions"] if d["id"] == a.id), None) if rep else None
    if not hit:
        raise Problem(f"No decision with id {a.id}.")
    f = Path(a.out) / "journal.csv"
    new = not f.exists()
    safe = lambda s: "'" + s if s[:1] in ("=", "+", "-", "@") else s  # a name must not become a formula in Excel
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new:
            w.writerow(["written", "id", "answer", "action", "what", "note"])
        w.writerow([dt.datetime.now().isoformat(timespec="minutes"), a.id, a.answer, hit["do"], safe(clean(hit["what"])), safe(clean(a.note, 300))])
    print(f"Saved: {hit['do']} {clean(hit['what'])}: {a.answer}")
    if a.answer == "yes":
        print("The owner does this in Ads Manager: " + hit["step"])


def cmd_history(_, a):
    rows, reps = read_journal(a.out), load_reports(a.out)
    if not rows:
        print("No decisions saved yet.")
        return

    def total(rep, key):
        g = [i for i in rep["ads"] if not key or (i["campaign"] == key[0] and i["adset"] == key[1] and key[2] in (None, i["ad"]))]
        if not g:
            return "not in the file"
        s, k = sum(i["spend"] for i in g), sum(i["results"] for i in g)
        return f"{money(s, rep['currency'])} spent, {k:.0f} results" + (f" at {money(s / k, rep['currency'])} each" if k else "")

    for r in rows.values():
        stamp = r["id"].rsplit("-", 1)[0]
        rep = reps.get(stamp)
        print(f"{r['id']} {r['action']} {r['what']}: {r['answer']}. {r['note']}".rstrip())
        if not rep:
            continue
        key = next((d["key"] for d in rep["decisions"] if d["id"] == r["id"]), None)
        print(f"  that week: {total(rep, key)}")
        later = sorted((s for s in reps if reps[s]["last"] > rep["last"]), key=lambda s: reps[s]["last"])
        print(f"  latest week: {total(reps[later[-1]], key)}" if later else "  no newer report yet")
    print("A change after a decision doesn't prove the decision caused it.")


def cmd_demo(_, a):
    d = ROOT / "demo"
    a.file, a.previous, a.today, a.map, a.store_orders = d / "this-week.csv", d / "last-week.csv", "2026-12-15", None, 61
    a.day_first = False
    a.out = str(d / "output")
    print("DEMO. The shop and all numbers are made up.\n")
    cmd_week(load_profile(d / "business.json"), a)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default=str(HOME / "business.json"))
    ap.add_argument("--out", default=str(HOME))
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("demo", "profile", "plan", "history"):
        sub.add_parser(n)
    w = sub.add_parser("week")
    w.add_argument("file")
    w.add_argument("--previous")
    w.add_argument("--store-orders", type=int, help="all orders or leads in the same days by your own records")
    w.add_argument("--map", action="append", metavar='key="Column"')
    w.add_argument("--day-first", action="store_true", help="dates in the file are day/month/year")
    w.add_argument("--today", help=argparse.SUPPRESS)
    d = sub.add_parser("decide")
    d.add_argument("id")
    d.add_argument("answer", choices=["yes", "no"])
    d.add_argument("note", nargs="?", default="")
    a = ap.parse_args()
    run = {"demo": cmd_demo, "profile": cmd_profile, "plan": cmd_plan, "week": cmd_week, "decide": cmd_decide, "history": cmd_history}
    try:
        run[a.cmd](load_profile(a.profile) if a.cmd in ("profile", "plan", "week") else None, a)
    except Problem as e:
        print(f"STOP: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
