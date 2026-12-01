#!/usr/bin/env python3
"""A comparison: 2 to 6 things (products, prices, plans, tools, services, models, accounts) set side by side on the same
measures, every value with its source (references/compare.md).

    python3 compare.py <run folder>                          check compare.json, do the numbers:
                                                             compare_result.json + COMPARE.md
    python3 compare.py <run folder> --check                  check compare.json only, write nothing
    python3 compare.py <run folder> --from-runs A B [C ...]  write compare.json from 2 to 6 REA Viral account runs
                                                             (analysis.json, radar.json), then do the numbers
    options: --max-age DAYS (default: compare.json "max_age_days", else 30)   --force (with --from-runs: replace it)

What it does: checks that every value has a source with a date, that the question and the conditions (what was held
equal) are written down, that each measure says which way is better; computes the measures made from other measures
(cost per 1,000 frames = price per hour / frames per hour x 1000), the best of every row (ties within 1 %), how far each
item sits from the best, the ranking on the main measure, the rows each item wins, and the facts a verdict may use.
A value that is not like for like ("unlike") is shown, marked, and never wins its row; a vendor's own figure is marked.
A value listed in another unit is converted here ("convert": {"times": 30, "why": "listed per day"}), never by eye; a
page's own date ("dated" on its source) counts for staleness when it is older than the day it was read; a measure made
from ONE other measure (100 hours = price x 100) is shown but does not count again in the rows won.

Exit 0 = done (notes may follow), 1 = compare.json has lines to fix (each printed as FIX: ...), 2 = cannot run.
"""
import argparse
import datetime as dt
import math
import os
import re
import sys

sys.dont_write_bytecode = True  # imports leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import die, median, read_json, write_json, write_text  # noqa: E402

SCHEMA = "rea-viral/compare@1"
RESULT_SCHEMA = "rea-viral/compare-result@1"
BETTER = ("lower", "higher", "yes", "no", "none")
FORMATS = ("money", "number", "percent", "compact", "x", "duration", "yes_no", "text")
SOURCE_KINDS = ("list_price", "page", "measured", "our_test", "third_party", "vendor_claim", "user_data")
OPS = ("divide", "multiply", "sum", "minus")
MIN_ITEMS, MAX_ITEMS, MAX_METRICS = 2, 6, 8
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,40}$")
NETWORK = {"x": "X", "threads": "Threads", "tiktok": "TikTok", "instagram": "Instagram", "youtube": "YouTube",
           "linkedin": "LinkedIn", "bluesky": "Bluesky"}
CLAIM_MARK, UNLIKE_MARK = "*", "†"


# ---------------------------------------------------------------------------------------------- numbers as words

def fmt_x(v):
    """Multiplier: integer at >= 10x, 1 decimal below, 2 decimals in 0.95..0.99 (never rounds up to 1x)."""
    if v is None:
        return "—"
    x = float(v)
    if round(abs(x), 1) >= 10:
        return "%d×" % round(x)
    if 0.95 <= x < 1.0:
        return "%.2f×" % x
    return ("%.1f" % x).rstrip("0").rstrip(".") + "×"


def fmt_gap(r):
    """How many times the best: 2 decimals under 1.1x so a 1 % gap never prints as 1x."""
    return ("%.2f×" % r) if r < 1.095 else fmt_x(r)


def _num(v, decimals=None):
    a = abs(float(v))
    if decimals is None:
        if float(v).is_integer():
            decimals = 0
        elif a >= 100:
            decimals = 0
        elif a >= 10:
            decimals = 1
        else:
            decimals = 2
    s = "{:,.{d}f}".format(float(v), d=decimals)
    if "." in s and decimals and decimals > 0:
        s = s.rstrip("0").rstrip(".")
    return s


def _compact(v):
    a = abs(float(v))
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if a >= div:
            q = float(v) / div
            return (("%.1f" % q).rstrip("0").rstrip(".") if abs(q) < 100 else "%d" % round(q)) + suf
    return _num(v, 0 if float(v).is_integer() else 1)


def _money(v, currency, decimals=None):
    a = abs(float(v))
    if decimals is None:
        if a >= 10 and float(v).is_integer():
            decimals = 0
        elif a >= 100:
            decimals = 0 if a >= 1000 else 2
        elif a < 10 and round(a, 3) != round(a, 2):
            decimals = 3
        else:
            decimals = 2
    s = "{:,.{d}f}".format(a, d=decimals)
    sign = "−" if float(v) < 0 else ""
    if re.match(r"^[A-Z]{3}$", currency or ""):
        return sign + s + " " + currency
    return sign + (currency or "$") + s


def _duration(v):
    s = float(v)
    if s < 60:
        return _num(s, 0 if s.is_integer() else 1) + " s"
    if s < 3600:
        m = s / 60.0
        return _num(m, 0 if m >= 10 or m.is_integer() else 1) + " min"
    h = s / 3600.0
    return _num(h, 0 if h >= 10 or h.is_integer() else 1) + " h"


def fmt_value(v, m, currency="$"):
    if v is None:
        return "—"
    f = m.get("format") or "number"
    if f == "yes_no":
        return "Yes" if v else "No"
    if f == "text":
        return str(v)
    if f == "money":
        return _money(v, currency, m.get("decimals"))
    if f == "percent":
        return _num(v, m.get("decimals") if m.get("decimals") is not None else (0 if abs(float(v)) >= 10 else 1)) + "%"
    if f == "compact":
        return _compact(v)
    if f == "x":
        return fmt_x(v)
    if f == "duration":
        return _duration(v)
    return _num(v, m.get("decimals"))


def short_date(value):
    try:
        y, m, d = str(value)[:10].split("-")
        return "%s %d, %s" % (["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][int(m) - 1], int(d), y)
    except (ValueError, IndexError):
        return str(value or "")


def parse_day(s):
    try:
        return dt.date(*[int(x) for x in str(s)[:10].split("-")])
    except (ValueError, TypeError):
        return None


def today():
    forced = os.environ.get("REA_NOW")
    if forced:
        d = parse_day(forced)
        if d:
            return d
    return dt.date.today()


# ---------------------------------------------------------------------------------------------- the check

class Check:
    def __init__(self):
        self.errors, self.notes = [], []

    def fix(self, msg):
        self.errors.append(msg)

    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)


def numeric(m):
    return (m.get("format") or "number") not in ("yes_no", "text")


def check_doc(doc, max_age):
    """Every rule compare.json must meet. Returns (Check, metrics by id, sources by id)."""
    c = Check()
    if doc.get("schema") != SCHEMA:
        c.fix('"schema" must be "%s"' % SCHEMA)
    if not str(doc.get("question") or "").strip():
        c.fix('"question": write the one question this comparison answers ("Where is it cheapest to rent one RTX 4090 '
              'by the hour?"): it decides the unit every value is put in')
    if not str(doc.get("conditions") or "").strip():
        c.fix('"conditions": write what was held equal for every item (the same spec, billing kind, region, currency, '
              'date, settings), e.g. "on-demand, 1 GPU, cheapest listed region, USD before tax"')
    as_of = doc.get("as_of")
    if as_of and not (DATE_RE.match(str(as_of)) and parse_day(as_of)):
        c.fix('"as_of": a date as YYYY-MM-DD')

    # the sources
    srcs = {}
    for i, s in enumerate(doc.get("sources") or []):
        where = "sources[%d]" % i
        sid = s.get("id")
        if not sid or not ID_RE.match(str(sid)):
            c.fix("%s: an \"id\" (letters, digits, - _ .)" % where)
            continue
        if sid in srcs:
            c.fix("%s: the id %r is used twice" % (where, sid))
        srcs[sid] = s
        if not (s.get("url") or s.get("file")):
            c.fix("source %s: a \"url\" (the page the value was read from) or a \"file\" (a file in the run, for our own "
                  "test or the user's data)" % sid)
        if s.get("kind") not in SOURCE_KINDS:
            c.fix("source %s: \"kind\" is one of %s" % (sid, ", ".join(SOURCE_KINDS)))
        rd = parse_day(s.get("read")) if DATE_RE.match(str(s.get("read") or "")) else None
        if not rd:
            c.fix("source %s: \"read\" = the day the value was read, YYYY-MM-DD (prices and specs change)" % sid)
        elif rd > today():
            c.fix("source %s: \"read\" %s is in the future" % (sid, s.get("read")))
        elif (today() - rd).days > max_age:
            s["_stale"] = True
            c.note("source %s was read %s, over %d days ago: read it again before posting, or the card says the data is "
                   "old" % (sid, s.get("read"), max_age))
        if s.get("dated") is not None:
            pd = parse_day(s.get("dated")) if DATE_RE.match(str(s.get("dated") or "")) else None
            if not pd:
                c.fix("source %s: \"dated\" = the date the page itself shows (\"Last updated ...\"), YYYY-MM-DD" % sid)
            elif (today() - pd).days > max_age and not s.get("_stale"):
                s["_stale"] = True
                c.note("source %s: the page itself is dated %s, over %d days ago: its values may not be today's; the "
                       "card says the data is old (or leave the item out)" % (sid, s.get("dated"), max_age))
        if s.get("kind") in ("list_price", "page", "third_party", "vendor_claim") and not str(s.get("quote") or "").strip():
            c.note("source %s: no \"quote\" (the exact line seen on the page): add it so the value can be checked" % sid)

    # the measures
    mets = {}
    metrics = doc.get("metrics") or []
    if not metrics:
        c.fix('"metrics": at least one measure')
    if len(metrics) > MAX_METRICS:
        c.fix('"metrics": %d measures; a comparison post holds %d at most: keep the ones that answer the question' % (
            len(metrics), MAX_METRICS))
    for i, m in enumerate(metrics):
        mid = m.get("id")
        where = "metrics[%d]" % i
        if not mid or not ID_RE.match(str(mid)):
            c.fix("%s: an \"id\"" % where)
            continue
        if mid in mets:
            c.fix("%s: the id %r is used twice" % (where, mid))
        mets[mid] = m
        if not str(m.get("label") or "").strip():
            c.fix("metric %s: a \"label\" (the words on the card)" % mid)
        f = m.get("format") or "number"
        if f not in FORMATS:
            c.fix("metric %s: \"format\" is one of %s" % (mid, ", ".join(FORMATS)))
        b = m.get("better")
        if b not in BETTER:
            c.fix("metric %s: \"better\" says which way wins: lower, higher (numbers), yes, no (yes/no), none (shown, "
                  "never a winner)" % mid)
        elif f == "yes_no" and b not in ("yes", "no", "none"):
            c.fix("metric %s: a yes/no measure is better when \"yes\", \"no\" or \"none\"" % mid)
        elif f == "text" and b != "none":
            c.fix("metric %s: a text measure has no winner: \"better\": \"none\"" % mid)
        elif f not in ("yes_no", "text") and b in ("yes", "no"):
            c.fix("metric %s: a number is better when \"lower\", \"higher\" or \"none\"" % mid)
        if m.get("gap") not in (None, "x", "percent"):
            c.fix("metric %s: \"gap\" is \"x\" (2.3×) or \"percent\" (−57%%)" % mid)
        d = m.get("derive")
        if d is not None:
            if not isinstance(d, dict) or d.get("op") not in OPS or not isinstance(d.get("of"), list) or not d.get("of") or \
                    (len(d.get("of")) < 2 and not isinstance(d.get("times"), (int, float))):
                c.fix("metric %s: \"derive\" is {\"op\": %s, \"of\": [metric ids: two or more, or one with "
                      "\"times\"], \"times\": a number}" % (mid, "|".join(OPS)))
            elif not numeric(m):
                c.fix("metric %s: a derived measure is a number" % mid)
    for mid, m in mets.items():
        d = m.get("derive")
        if isinstance(d, dict) and isinstance(d.get("of"), list):
            for ref in d["of"]:
                if ref not in mets:
                    c.fix("metric %s: derives from %r, which is not a metric" % (mid, ref))
                elif mets[ref].get("derive"):
                    c.fix("metric %s: derives from %r, itself derived: derive from the read values" % (mid, ref))
                elif not numeric(mets[ref]):
                    c.fix("metric %s: derives from %r, which is not a number" % (mid, ref))
    main = doc.get("main")
    if main not in mets:
        c.fix('"main": the id of the measure the items are ranked on (the one that answers the question)')
    elif mets[main].get("better") not in ("lower", "higher") or not numeric(mets[main]):
        c.fix('"main": %r must be a number with "better": "lower" or "higher"' % main)

    # the items
    items = doc.get("items") or []
    if len(items) < MIN_ITEMS:
        c.fix('"items": at least %d things to compare' % MIN_ITEMS)
    if len(items) > MAX_ITEMS:
        c.fix('"items": %d things; a comparison post holds %d at most: keep the %d that answer the question (the '
              'cheapest, the ones people ask about) or split it into two posts' % (len(items), MAX_ITEMS, MAX_ITEMS))
    ids = set()
    used = set()
    names = {}
    for it in items:
        nm = str(it.get("name") or "").strip().lower()
        if nm:
            names[nm] = names.get(nm, 0) + 1
    for nm, k in names.items():
        if k > 1:
            c.fix('two items are named "%s": a card shows the name alone, so put the plan or tier in it ("RunPod '
                  'Secure", "RunPod Community")' % nm)
    for i, it in enumerate(items):
        iid = it.get("id")
        where = "items[%d]" % i
        if not iid or not ID_RE.match(str(iid)):
            c.fix("%s: an \"id\"" % where)
            continue
        if iid in ids:
            c.fix("%s: the id %r is used twice" % (where, iid))
        ids.add(iid)
        if not str(it.get("name") or "").strip():
            c.fix("item %s: a \"name\"" % iid)
        vals = it.get("values") or {}
        for mid, m in mets.items():
            raw = vals.get(mid, "__missing__")
            if m.get("derive"):
                if mid in vals:
                    c.fix("item %s, %s: a derived measure is computed by compare.py: remove the value" % (iid, mid))
                continue
            if raw == "__missing__":
                c.fix("item %s, %s: no value. Write {\"v\": null, \"why\": \"not listed\"} when it cannot be had: "
                      "never leave it out, never guess it" % (iid, mid))
                continue
            if not isinstance(raw, dict):
                c.fix("item %s, %s: write the value as {\"v\": ..., \"source\": \"<source id>\"}" % (iid, mid))
                continue
            v = raw.get("v")
            if v is None:
                if not str(raw.get("why") or "").strip():
                    c.fix("item %s, %s: an empty value needs \"why\" (not listed, not offered, could not read)" % (iid, mid))
                continue
            f = m.get("format") or "number"
            if f == "yes_no" and not isinstance(v, bool):
                c.fix("item %s, %s: true or false" % (iid, mid))
            elif f == "text" and not isinstance(v, str):
                c.fix("item %s, %s: words" % (iid, mid))
            elif f not in ("yes_no", "text") and (isinstance(v, bool) or not isinstance(v, (int, float)) or
                                                   (isinstance(v, float) and (math.isnan(v) or math.isinf(v)))):
                c.fix("item %s, %s: a plain number (no units, no currency sign: %r)" % (iid, mid, v))
            sid = raw.get("source")
            if not sid:
                c.fix("item %s, %s: \"source\": the id of the source it was read from" % (iid, mid))
            elif sid not in srcs:
                c.fix("item %s, %s: source %r is not in \"sources\"" % (iid, mid, sid))
            else:
                used.add(sid)
            if raw.get("unlike") is not None and not str(raw.get("unlike")).strip():
                c.fix("item %s, %s: \"unlike\" says how it differs from the conditions" % (iid, mid))
            cv = raw.get("convert")
            if cv is not None:
                if not isinstance(cv, dict) or not isinstance(cv.get("times"), (int, float)) or isinstance(cv.get("times"), bool) \
                        or not str(cv.get("why") or "").strip() or not numeric(m):
                    c.fix("item %s, %s: \"convert\" is {\"times\": a number, \"why\": \"listed per day; 30-day month\"} "
                          "on a number" % (iid, mid))
    for sid in srcs:
        if sid not in used:
            c.note("source %s is not used by any value" % sid)
    return c, mets, srcs


# ---------------------------------------------------------------------------------------------- the numbers

def conv_note(raw):
    """The words for a converted value: "listed 0.005 x 30 (listed per day; 30-day month)"."""
    cv, v = raw.get("convert"), raw.get("v")
    if not cv or v is None:
        return None
    return "listed %s × %s (%s)" % (repr(v) if abs(float(v)) < 0.01 else _num(v), _num(cv["times"]), cv["why"])


def derive(op, vals, times):
    if op == "divide":
        out = vals[0]
        for v in vals[1:]:
            if v == 0:
                return None
            out = out / float(v)
    elif op == "multiply":
        out = 1.0
        for v in vals:
            out *= v
    elif op == "sum":
        out = sum(vals)
    else:
        out = vals[0] - sum(vals[1:])
    return out * float(times if times is not None else 1)


def is_tie(a, b, within):
    if a == b:
        return True
    big = max(abs(a), abs(b))
    return big > 0 and abs(a - b) / big <= within


def compute(doc, mets, srcs, max_age):
    currency = doc.get("currency") or "$"
    within = float(doc.get("tie_within") if doc.get("tie_within") is not None else 0.01)
    order = [m["id"] for m in doc.get("metrics") or []]
    items = doc.get("items") or []
    cells = {}  # (item id, metric id) -> cell
    for it in items:
        vals = it.get("values") or {}
        for mid in order:
            m = mets[mid]
            if m.get("derive"):
                continue
            raw = vals.get(mid) or {}
            s = srcs.get(raw.get("source")) or {}
            v0, cv = raw.get("v"), raw.get("convert")
            if cv and v0 is not None:
                v0 = round(float(v0) * float(cv["times"]), 6)
            cells[(it["id"], mid)] = {
                "v": v0, "why": raw.get("why"), "source": raw.get("source"),
                "note": "; ".join(x for x in (raw.get("note"), conv_note(raw)) if x) or None,
                "unlike": raw.get("unlike"), "claim": s.get("kind") == "vendor_claim", "stale": bool(s.get("_stale")),
                "kind": s.get("kind"), "derived": False,
            }
    for it in items:
        for mid in order:
            m = mets[mid]
            d = m.get("derive")
            if not d:
                continue
            ins = [cells[(it["id"], ref)] for ref in d["of"]]
            missing = [ref for ref, cc in zip(d["of"], ins) if cc["v"] is None]
            v = None if missing else derive(d["op"], [float(cc["v"]) for cc in ins], d.get("times"))
            unl = [cc["unlike"] for cc in ins if cc["unlike"]]
            cells[(it["id"], mid)] = {
                "v": v, "why": ("needs %s" % ", ".join(mets[r]["label"] for r in missing)) if missing else
                (None if v is not None else "cannot divide by zero"),
                "note": None, "source": "compare.py", "unlike": unl[0] if unl else None,
                "claim": any(cc["claim"] for cc in ins), "stale": any(cc["stale"] for cc in ins), "kind": "derived",
                "derived": True,
            }

    out_metrics = []
    for mid in order:
        m = mets[mid]
        b = m.get("better")
        col = [(it["id"], cells[(it["id"], mid)]) for it in items]
        fair = [(iid, cc) for iid, cc in col if cc["v"] is not None and not cc["unlike"]]
        winners, best = [], None
        if b in ("lower", "higher") and fair:
            best = (min if b == "lower" else max)(float(cc["v"]) for _, cc in fair)
            if len(fair) >= 2:  # one value alone beats nobody: no winner, no light
                winners = [iid for iid, cc in fair if is_tie(float(cc["v"]), best, within)]
        elif b in ("yes", "no") and fair:
            want = b == "yes"
            have = [iid for iid, cc in fair if bool(cc["v"]) == want]
            if have and len(have) < len(fair):
                winners = have
        gap_kind = m.get("gap") or ("x" if b == "lower" else "percent")
        for iid, cc in col:
            cc["text"] = fmt_value(cc["v"], m, currency)
            cc["best"] = iid in winners
            cc["tie"] = cc["best"] and len(winners) > 1
            cc["gap"], cc["gap_text"] = None, None
            if b in ("lower", "higher") and best is not None and cc["v"] is not None and not cc["unlike"] and len(fair) >= 2:
                v = float(cc["v"])
                if cc["best"]:
                    cc["gap_text"] = ("Tie" if cc["tie"] else ("Lowest" if b == "lower" else "Highest"))
                elif gap_kind == "x":
                    r = (v / best) if b == "lower" else (best / v if v else None)
                    if r is not None and best > 0 and v > 0:
                        cc["gap"] = round(r, 4)
                        cc["gap_text"] = fmt_gap(r)
                else:
                    if best:
                        p = (v - best) / abs(best) * 100.0
                        cc["gap"] = round(p, 2)
                        cc["gap_text"] = ("+" if p > 0 else "−") + _num(abs(p), 0 if abs(p) >= 10 else 1) + "%"
            cc["mark"] = (UNLIKE_MARK if cc["unlike"] else "") + (CLAIM_MARK if cc["claim"] else "")
        out_metrics.append({
            "id": mid, "label": m.get("label"), "unit": m.get("unit") or "", "better": b, "format": m.get("format") or "number",
            "derived": bool(m.get("derive")), "gap": gap_kind if b in ("lower", "higher") else None,
            "counts": b != "none" and not (m.get("derive") and len(m["derive"].get("of") or []) == 1) and m.get("counts") is not False,
            "winner_ids": winners, "tie": len(winners) > 1,
            "best_value": best, "best_text": fmt_value(best, m, currency) if best is not None else None,
            "fair_values": len(fair), "note": m.get("note"),
        })

    # the ranking on the main measure: fair values best first, then unlike ones, then the empty ones
    main = doc["main"]
    mb = mets[main]["better"]

    def key(it):
        cc = cells[(it["id"], main)]
        if cc["v"] is None:
            return (2, 0)
        v = float(cc["v"])
        return (1 if cc["unlike"] else 0, v if mb == "lower" else -v)
    ranked = sorted(items, key=key)
    rank_of = {it["id"]: i + 1 for i, it in enumerate(ranked)}

    scored = [m for m in out_metrics if m["counts"] and m["fair_values"] >= 2 and m["winner_ids"]]
    out_items = []
    for it in ranked:
        iid = it["id"]
        won = sum(1 for m in scored if m["winner_ids"] == [iid])
        tied = sum(1 for m in scored if iid in m["winner_ids"] and len(m["winner_ids"]) > 1)
        vals = {}
        for mid in order:
            cc = cells[(iid, mid)]
            vals[mid] = {k: cc[k] for k in ("v", "text", "mark", "best", "tie", "gap", "gap_text", "why", "note", "source",
                                              "unlike", "claim", "stale", "derived")}
        out_items.append({"id": iid, "name": it.get("name"), "sub": it.get("sub") or "", "url": it.get("url"),
                          "rank": rank_of[iid], "won": won, "tied": tied, "values": vals})

    mm = next(m for m in out_metrics if m["id"] == main)
    fair_main = [x for x in out_items if x["values"][main]["v"] is not None and not x["values"][main]["unlike"]]
    facts = {"count": len(out_items), "rows_scored": len(scored), "label": mm["label"], "unit": mm["unit"],
             "better": mb}
    if len(fair_main) >= 2:
        top, last = fair_main[0], fair_main[-1]
        tv, lv = float(top["values"][main]["v"]), float(last["values"][main]["v"])
        spread = (lv / tv if mb == "lower" else tv / lv) if tv and lv else None
        facts.update({
            "best": top["name"], "best_id": top["id"], "best_value": top["values"][main]["text"],
            "worst": last["name"], "worst_id": last["id"], "worst_value": last["values"][main]["text"],
            "spread": fmt_gap(spread) if spread else None, "spread_v": round(spread, 4) if spread else None,
            "tie_at_top": len(mm["winner_ids"]) > 1,
        })
        if len(out_items) == 2 and len(fair_main) == 2:
            a, b2 = out_items[0], out_items[1]
            facts.update({"winner": a["name"], "loser": b2["name"], "winner_value": a["values"][main]["text"],
                          "loser_value": b2["values"][main]["text"], "gap": b2["values"][main]["gap_text"],
                          "score": "%d\u2060–\u2060%d" % (a["won"], b2["won"]), "ties": sum(1 for m in scored if m["tie"])})
    if len(fair_main) < 2:
        facts["no_winner"] = "fewer than 2 items have a fair value for %s" % mm["label"]

    stale = sorted(set(s for s, v in srcs.items() if v.get("_stale")))
    claims = any(x["values"][mid]["claim"] for x in out_items for mid in order)
    unlike = [(x["name"], mets[mid]["label"], x["values"][mid]["unlike"]) for x in out_items for mid in order
              if x["values"][mid]["unlike"]]
    reads = sorted(set(str(s.get("read"))[:10] for s in srcs.values() if s.get("read")))
    return {
        "schema": RESULT_SCHEMA,
        "question": doc.get("question"), "subject": doc.get("subject") or "", "conditions": doc.get("conditions"),
        "as_of": doc.get("as_of") or (reads[-1] if reads else None), "read_from": reads[0] if reads else None,
        "currency": currency, "tie_within": within, "max_age_days": max_age,
        "disclosure": doc.get("disclosure") or "", "item_word": doc.get("item_word") or "",
        "main": main, "metrics": out_metrics, "items": out_items, "ranking": [x["id"] for x in out_items],
        "facts": facts, "stale_sources": stale, "has_claims": claims,
        "unlike": [{"item": a, "metric": b, "why": w} for a, b, w in unlike],
        "sources": [dict((k, v) for k, v in s.items() if not k.startswith("_")) for s in (doc.get("sources") or [])],
    }


# ---------------------------------------------------------------------------------------------- COMPARE.md

def md_cell(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def compare_md(r):
    out = ["# %s" % md_cell(r["question"]), ""]
    out.append("**Held equal:** %s  " % md_cell(r["conditions"]))
    out.append("**Read:** %s%s  " % (short_date(r["read_from"]), "" if r["read_from"] == r["as_of"] else " to " + short_date(r["as_of"])))
    if r.get("disclosure"):
        out.append("**Disclosure:** %s  " % md_cell(r["disclosure"]))
    out.append("")
    mets = r["metrics"]
    head = ["#", "Item"] + ["%s%s%s" % (m["label"], (" (%s)" % m["unit"]) if m["unit"] else "",
                                        {"lower": " ↓", "higher": " ↑", "yes": " ✓", "no": " ✗"}.get(m["better"], ""))
                            for m in mets]
    out.append("| " + " | ".join(md_cell(h) for h in head) + " |")
    out.append("|" + "---|" * len(head))
    for x in r["items"]:
        row = [str(x["rank"]), md_cell(x["name"]) + ((" · " + md_cell(x["sub"])) if x["sub"] else "")]
        for m in mets:
            c = x["values"][m["id"]]
            t = c["text"] + c["mark"] if c["v"] is not None else "— (%s)" % md_cell(c["why"] or "no value")
            if c["best"]:
                t = "**%s**%s" % (c["text"] + c["mark"], " (tie)" if c["tie"] else "")
            row.append(md_cell(t))
        out.append("| " + " | ".join(row) + " |")
    out.append("")
    out.append("↓ lower is better · ↑ higher is better · **bold** = best of the row (ties within %s%%)%s%s" % (
        _num(r["tie_within"] * 100, 1), " · %s the vendor's own figure" % CLAIM_MARK if r["has_claims"] else "",
        " · %s not like for like" % UNLIKE_MARK if r["unlike"] else ""))
    out.append("")
    f = r["facts"]
    main = next(m for m in mets if m["id"] == r["main"])
    out.append("## Ranked on %s" % main["label"])
    out.append("")
    for x in r["items"]:
        c = x["values"][r["main"]]
        gap = c["gap_text"] or ""
        if gap and gap not in ("Lowest", "Highest", "Tie"):
            gap = (gap + " the lowest") if main["better"] == "lower" and main["gap"] == "x" else (
                (gap + " vs the best") if main["gap"] == "percent" else (gap + " below the best"))
        out.append("%d. %s: %s%s%s · rows won: %d%s" % (
            x["rank"], x["name"], c["text"] + c["mark"] if c["v"] is not None else "— (%s)" % (c["why"] or "no value"),
            (" " + main["unit"]) if main["unit"] and c["v"] is not None else "", (" · " + gap) if gap else "",
            x["won"], (" (+%d shared)" % x["tied"]) if x["tied"] else ""))
    out.append("")
    out.append("## Facts a verdict may use (computed, MEASURED)")
    out.append("")
    for k in ("best", "best_value", "worst", "worst_value", "spread", "winner", "winner_value", "loser", "loser_value",
              "gap", "score", "ties", "no_winner"):
        if f.get(k) is not None:
            out.append("- `{%s}`: %s" % (k, md_cell(f[k])))
    out.append("")
    if r["unlike"] or r["stale_sources"]:
        out.append("## Read before posting")
        out.append("")
        for u in r["unlike"]:
            out.append("- %s, %s: not like for like (%s): shown, never the winner of its row" % (u["item"], u["metric"], u["why"]))
        for s in r["stale_sources"]:
            out.append("- source %s is over %d days old: read it again" % (s, r["max_age_days"]))
        out.append("")
    out.append("## Sources (SEEN unless marked)")
    out.append("")
    for s in r["sources"]:
        where = s.get("url") or s.get("file")
        q = (' "%s"' % md_cell(s["quote"])) if s.get("quote") else ""
        out.append("- **%s** (%s, read %s): %s%s" % (s["id"], s.get("kind"), s.get("read"), where, q))
    out.append("")
    out.append("Every value above was read from its source on the day shown (SEEN), or computed by compare.py from those "
               "values (MEASURED). Prices and specs change: the date goes on every card.")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------- from account runs

def from_runs(folder, runs):
    """compare.json for 2 to 6 social accounts, from their REA Viral account runs (analysis.json, radar.json)."""
    if not MIN_ITEMS <= len(runs) <= MAX_ITEMS:
        die("--from-runs takes %d to %d account run folders" % (MIN_ITEMS, MAX_ITEMS))
    items, sources, nets, metric_names = [], [], set(), set()
    for i, run in enumerate(runs):
        run = os.path.abspath(run)
        ap = os.path.join(run, "analysis.json")
        if not os.path.exists(ap):
            die("no analysis.json in %s: run analyze.py on it first (references/account-run.md)" % run)
        an = read_json(ap)
        rp = os.path.join(run, "radar.json")
        rd = read_json(rp) if os.path.exists(rp) else {}
        acc = an.get("account") or {}
        cnt = an.get("counts") or {}
        handle = str(acc.get("handle") or os.path.basename(run)).lstrip("@")
        net = acc.get("network") or ""
        nets.add(net)
        metric_names.add(an.get("metric") or "views")
        sid = "s%d" % (i + 1)
        sources.append({"id": sid, "kind": "measured", "file": os.path.relpath(ap, folder),
                        "read": str(acc.get("read_at") or "")[:10] or today().isoformat(),
                        "note": "REA Viral account run of @%s (analyze.py%s)" % (handle, ", radar.py" if rd else "")})
        scored = cnt.get("scored") or 0
        inw = [p for p in (an.get("posts") or []) if p.get("in_window")]
        vpf = median([p.get("views_per_follower") for p in inw])
        fmts = [x for x in (rd.get("formats") or []) if x.get("lift") is not None]
        best_f = max(fmts, key=lambda x: float(x["lift"])) if fmts else None
        pw = ((an.get("timeline") or {}).get("rhythm") or {}).get("posts_per_week")
        med = (an.get("baseline") or {}).get("median_value_window")

        def val(v, why, note=None):
            out = {"v": v, "source": sid} if v is not None else {"v": None, "why": why}
            if note and v is not None:
                out["note"] = note
            return out
        iid = re.sub(r"[^A-Za-z0-9_.-]", "-", handle)[:40] or ("a%d" % (i + 1))
        items.append({"id": iid, "name": "@" + handle,
                      "sub": "%s · %d posts scored" % (NETWORK.get(net, net or "?"), scored),
                      "url": acc.get("url"),
                      "values": {
                          "hit_rate": val(round(100.0 * (cnt.get("hits") or 0) / scored, 1) if scored else None, "no scored posts"),
                          "median": val(med, "no posts in the window"),
                          "per_follower": val(round(vpf, 3) if vpf is not None else None, "followers not known"),
                          "best_format": val(float(best_f["lift"]) if best_f else None, "no radar.json (run radar.py)",
                                             best_f.get("name") if best_f else None),
                          "followers": val(acc.get("followers"), "not read"),
                          "per_week": val(pw, "no dated posts in the window"),
                      }})
    metric = sorted(metric_names)[0] if len(metric_names) == 1 else "views"
    doc = {
        "schema": SCHEMA,
        "question": "Which of these accounts gets the most out of each post?",
        "subject": "%d accounts" % len(items),
        "conditions": "Each account's own posts in its run window; a hit = a post at 2× or more of that account's own "
                      "usual; read by REA Viral account runs",
        "item_word": "Account",
        "main": "hit_rate",
        "metrics": [
            {"id": "hit_rate", "label": "Hit rate", "unit": "posts at 2× usual", "format": "percent", "better": "higher"},
            {"id": "median", "label": "Median %s" % metric, "unit": "a post", "format": "compact", "better": "higher"},
            {"id": "per_follower", "label": "Views per follower", "unit": "median", "format": "number", "better": "higher"},
            {"id": "best_format", "label": "Best format", "unit": "vs usual", "format": "x", "better": "higher"},
            {"id": "followers", "label": "Followers", "format": "compact", "better": "none"},
            {"id": "per_week", "label": "Posts a week", "format": "number", "better": "none"},
        ],
        "items": items,
        "sources": sources,
    }
    if len(nets) > 1:
        for it in items:
            for mid in ("median", "per_follower"):
                if it["values"][mid].get("v") is not None:
                    it["values"][mid]["unlike"] = "different networks count views differently"
        doc["conditions"] += "; the accounts are on different networks (views are not like for like)"
    return doc


# ---------------------------------------------------------------------------------------------- main

def main(argv):
    ap = argparse.ArgumentParser(description="A comparison of 2 to 6 items with sourced values (references/compare.md).")
    ap.add_argument("folder")
    ap.add_argument("--check", action="store_true", help="check compare.json only, write nothing")
    ap.add_argument("--from-runs", nargs="+", metavar="RUN", help="2 to 6 REA Viral account run folders")
    ap.add_argument("--force", action="store_true", help="with --from-runs: replace an existing compare.json")
    ap.add_argument("--max-age", type=int, help="days before a source counts as old (default 30)")
    a = ap.parse_args(argv)
    folder = os.path.abspath(a.folder)
    path = os.path.join(folder, "compare.json")
    if a.from_runs:
        if os.path.exists(path) and not a.force:
            die("%s exists: --force replaces it" % path)
        os.makedirs(folder, exist_ok=True)
        write_json(path, from_runs(folder, a.from_runs))
        print("wrote %s from %d account runs" % (os.path.relpath(path), len(a.from_runs)))
    if not os.path.exists(path):
        die("no compare.json in %s (references/compare.md has its shape)" % folder)
    try:
        doc = read_json(path)
    except ValueError as e:
        die("compare.json does not parse: %s" % e)
    max_age = a.max_age if a.max_age is not None else int(doc.get("max_age_days") or 30)
    c, mets, srcs = check_doc(doc, max_age)
    for n in c.notes:
        print("note: " + n)
    if c.errors:
        for e in c.errors:
            print("FIX: " + e)
        print("NOT DONE: %d line%s of compare.json to fix" % (len(c.errors), "" if len(c.errors) == 1 else "s"))
        return 1
    if a.check:
        print("compare.json passes: %d items, %d measures" % (len(doc["items"]), len(doc["metrics"])))
        return 0
    r = compute(doc, mets, srcs, max_age)
    write_json(os.path.join(folder, "compare_result.json"), r)
    write_text(os.path.join(folder, "COMPARE.md"), compare_md(r))
    f = r["facts"]
    print("compare_result.json: %d items, %d measures, ranked on %s" % (len(r["items"]), len(r["metrics"]), f["label"]))
    for x in r["items"]:
        c0 = x["values"][r["main"]]
        print("  %d. %s: %s%s  rows won %d" % (x["rank"], x["name"], c0["text"] + c0["mark"],
                                              (" (" + c0["gap_text"] + ")") if c0["gap_text"] else "", x["won"]))
    if f.get("no_winner"):
        print("note: no winner: " + f["no_winner"])
    if r["stale_sources"]:
        print("note: old sources (%s): the card will say so" % ", ".join(r["stale_sources"]))
    print("COMPARE.md: the table, the ranking, the facts and the sources")
    print("next: post_card.py %s (versus for 2 items: v1-v4, comparison for 3-6: m1-m4)" % a.folder)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
