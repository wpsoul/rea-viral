#!/usr/bin/env python3
"""Tests for a comparison (0.6.0): compare.py's rules and numbers, --from-runs, and the versus (v1-v4) and comparison
(m1-m4) post cards.

    python3 tests/test_compare.py [--work DIR]

Data: fixtures/compare-gpu-rtx4090 (six real RTX 4090 offers read 2026-12-01, each with its page and quote; the clock is
fixed to that day with REA_NOW), fixtures/compare-accounts-long (made-up accounts, long names), small made-up
comparisons written here, and the made-up account runs of make_fixtures.py for --from-runs.
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SK = os.path.join(REPO, "skill", "scripts")
GPU = os.path.join(HERE, "fixtures", "compare-gpu-rtx4090")
ACC = os.path.join(HERE, "fixtures", "compare-accounts-long")
PLAYWRIGHT = next((p for p in (os.environ.get("REA_PLAYWRIGHT"), os.path.join(HERE, "node_modules", "playwright"),
                               os.path.expanduser("~/.cache/rea-viral/node_modules/playwright-core")) if p and os.path.isdir(p)), "")
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", REA_NOW="2026-12-01")
if PLAYWRIGHT and not ENV.get("REA_PLAYWRIGHT"):
    ENV["REA_PLAYWRIGHT"] = PLAYWRIGHT

PASS = FAIL = 0


def ok(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL:", msg)


def run(script, args):
    return subprocess.run([sys.executable, "-I", os.path.join(SK, script)] + args, capture_output=True, text=True, env=ENV)


def png_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
    except OSError:
        return None
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


def copy_fixture(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def small(values, better="lower", fmt="money", extra_items=None):
    """A made-up comparison: one measure, items a..n with the given values (None = empty)."""
    items = []
    for i, v in enumerate(values):
        iid = "abcdefgh"[i]
        items.append({"id": iid, "name": "Item " + iid.upper(),
                      "values": {"m": ({"v": v, "source": "s"} if v is not None else {"v": None, "why": "not listed"})}})
    return {"schema": "rea-viral/compare@1", "question": "Which is best?", "conditions": "made up", "as_of": "2026-12-01",
            "main": "m", "metrics": [{"id": "m", "label": "Price", "unit": "per hour", "format": fmt, "better": better}],
            "items": items + (extra_items or []),
            "sources": [{"id": "s", "kind": "list_price", "url": "https://example.com", "read": "2026-12-01", "quote": "x"}]}


def result_of(work, name, doc):
    folder = os.path.join(work, name)
    save(os.path.join(folder, "compare.json"), doc)
    r = run("compare.py", [folder])
    rp = os.path.join(folder, "compare_result.json")
    return r, (load(rp) if r.returncode == 0 and os.path.exists(rp) else None), folder


def main(argv):
    work = argv[argv.index("--work") + 1] if "--work" in argv else tempfile.mkdtemp(prefix="rea-compare-")
    os.makedirs(work, exist_ok=True)

    # 1. the real run: numbers, ranking, ties, conversion, unlike, one-source derived measure
    g = copy_fixture(GPU, os.path.join(work, "gpu"))
    r = run("compare.py", [g])
    ok(r.returncode == 0, "compare.py on the GPU run: " + r.stdout + r.stderr)
    res = load(os.path.join(g, "compare_result.json"))
    ok(res["ranking"] == ["novita", "runpod-community", "simplepod", "salad", "vast", "runpod-secure"], "ranking: %s" % res["ranking"])
    m = dict((x["id"], x) for x in res["metrics"])
    it = dict((x["id"], x) for x in res["items"])
    ok(m["price_hr"]["winner_ids"] == ["novita"], "price winner")
    ok(sorted(m["storage"]["winner_ids"]) == ["runpod-community", "runpod-secure", "simplepod"] and m["storage"]["tie"], "storage: three-way tie at $0.10")
    ok(it["novita"]["values"]["storage"]["v"] == 0.15 and "listed 0.005 × 30" in (it["novita"]["values"]["storage"]["note"] or ""),
       "storage converted per day x 30 by the script: %s" % it["novita"]["values"]["storage"])
    ok(m["spot_hr"]["winner_ids"] == ["salad"], "interruptible: Salad $0.16 beats Novita $0.17 (6 %%), Vast's bid is unlike: %s" % m["spot_hr"]["winner_ids"])
    ok(it["vast"]["values"]["spot_hr"]["mark"] == "†" and not it["vast"]["values"]["spot_hr"]["best"], "unlike value marked and never best")
    ok(m["hours100"]["counts"] is False and it["novita"]["values"]["hours100"]["text"] == "$33", "100 hours: derived from one measure, shown ($33), not counted")
    ok(it["runpod-community"]["values"]["price_hr"]["gap_text"] == "1.03×" and it["runpod-secure"]["values"]["price_hr"]["gap_text"] == "2.7×",
       "gaps: 1.03x (never 1x) and 2.7x")
    ok(it["vast"]["values"]["price_hr"]["text"] == "$0.468", "money keeps the third decimal: %s" % it["vast"]["values"]["price_hr"]["text"])
    ok(res["facts"]["best"] == "Novita AI" and res["facts"]["spread"] == "2.7×", "facts: %s" % res["facts"])
    md = open(os.path.join(g, "COMPARE.md"), encoding="utf-8").read()
    ok("**$0.33**" in md and "runpod.io/pricing" in md and "not like for like" in md, "COMPARE.md holds the table, the sources and the marks")

    # 2. every rule that stops a comparison
    base = load(os.path.join(GPU, "compare.json"))

    def bad(change, needle, label):
        doc = json.loads(json.dumps(base))
        change(doc)
        folder = os.path.join(work, "bad")
        if os.path.exists(folder):
            shutil.rmtree(folder)
        save(os.path.join(folder, "compare.json"), doc)
        rr = run("compare.py", [folder, "--check"])
        ok(rr.returncode == 1 and needle in rr.stdout, "%s: wanted FIX with %r, got %d %s" % (label, needle, rr.returncode, rr.stdout[-400:]))
    bad(lambda d: d.pop("question"), '"question"', "no question")
    bad(lambda d: d.update(conditions=""), '"conditions"', "no conditions")
    bad(lambda d: d["items"][0]["values"]["price_hr"].pop("source"), '"source"', "value without a source")
    bad(lambda d: d["sources"][0].pop("read"), '"read"', "source without the day read")
    bad(lambda d: d["items"][1].update(name="Novita AI"), "two items are named", "two names alike")
    bad(lambda d: d["items"].append(dict(d["items"][0], id="seven", name="Seventh")), "holds 6 at most", "seven items")
    bad(lambda d: d["items"][0]["values"].pop("spot_hr"), "never leave it out", "a measure left out")
    bad(lambda d: d["items"][0]["values"].update(spot_hr={"v": None}), '"why"', "empty without why")
    bad(lambda d: d["items"][0]["values"].update(hours100={"v": 33, "source": "novita-od"}), "computed by compare.py", "a value for a derived measure")
    bad(lambda d: d["items"][0]["values"]["price_hr"].update(source="nope"), "not in \"sources\"", "unknown source")
    bad(lambda d: d.update(main="nope"), '"main"', "main not a measure")
    bad(lambda d: d["metrics"][0].update(better="cheaper"), '"better"', "better not a direction")
    bad(lambda d: d["items"][0]["values"]["price_hr"].update(v="$0.33"), "a plain number", "a value with its currency sign")
    bad(lambda d: d["items"][0]["values"]["storage"].update(convert={"times": 30}), '"convert"', "convert without why")
    bad(lambda d: d["sources"][0].update(read="2027-01-01"), "in the future", "read in the future")

    # 3. old sources: read long ago, or a page with its own old date
    doc = json.loads(json.dumps(base))
    doc["sources"][0]["read"] = "2026-10-01"
    rr, res2, _ = result_of(work, "stale-read", doc)
    ok(res2 and "novita-od" in res2["stale_sources"] and "over 30 days ago" in rr.stdout, "stale read flagged: " + rr.stdout[-300:])
    doc = json.loads(json.dumps(base))
    doc["sources"][3]["dated"] = "2024-07-24"
    rr, res3, _ = result_of(work, "stale-dated", doc)
    ok(res3 and "runpod-community" in res3["stale_sources"] and "dated 2024-07-24" in rr.stdout, "page's own old date flagged: " + rr.stdout[-300:])

    # 4. one value alone beats nobody; ties within 1 %; a higher-is-better gap in percent
    rr, r4, _ = result_of(work, "lone", small([0.30, None]))
    ok(r4 and r4["metrics"][0]["winner_ids"] == [] and r4["items"][0]["values"]["m"]["gap_text"] is None, "lone value: no winner, no gap")
    rr, r5, _ = result_of(work, "tie", small([0.340, 0.343, 0.40]))
    ok(r5 and sorted(r5["metrics"][0]["winner_ids"]) == ["a", "b"], "0.34 and 0.343 tie (within 1 %)")
    rr, r6, _ = result_of(work, "notie", small([0.34, 0.35]))
    ok(r6 and r6["metrics"][0]["winner_ids"] == ["a"], "0.34 and 0.35 do not tie (2.9 %)")
    rr, r7, _ = result_of(work, "higher", small([31, 19, 8], better="higher", fmt="percent"))
    ok(r7 and [x["values"]["m"]["gap_text"] for x in r7["items"]] == ["Highest", "−39%", "−74%"],
       "higher is better: gaps in percent: %s" % ([x["values"]["m"]["gap_text"] for x in r7["items"]] if r7 else rr.stdout))

    # 5. accounts from REA Viral account runs
    fx = os.path.join(work, "fx")
    subprocess.run([sys.executable, os.path.join(HERE, "make_fixtures.py"), "--out", fx], capture_output=True, text=True, env=ENV)
    runs = [os.path.join(fx, "main"), os.path.join(fx, "writing_x")]
    for rf in runs:
        run("analyze.py", [rf])
        run("radar.py", [rf])
    acc = os.path.join(work, "accounts")
    rr = run("compare.py", [acc, "--from-runs"] + runs)
    ok(rr.returncode == 0, "compare.py --from-runs: " + rr.stdout + rr.stderr)
    if rr.returncode == 0:
        d = load(os.path.join(acc, "compare.json"))
        ok(d["main"] == "hit_rate" and len(d["items"]) == 2 and all(s["kind"] == "measured" for s in d["sources"]),
           "from runs: hit rate is the main measure, the runs are the sources")
        nets = set(load(os.path.join(rf, "analysis.json"))["account"].get("network") for rf in runs)
        unl = any(v.get("unlike") for x in d["items"] for v in x["values"].values())
        ok(unl == (len(nets) > 1), "views marked unlike only across networks (%s)" % nets)
        rr = run("compare.py", [acc, "--from-runs"] + runs)
        ok(rr.returncode == 2 and "--force" in rr.stderr, "--from-runs never replaces compare.json without --force")

    # 6. the cards: drafts, picks, the lit rows match the score, placeholder checks
    rr = run("post_card.py", [g, "--html-only"])
    spec = load(os.path.join(g, "card.json"))
    ok(rr.returncode == 0 and spec["type"] == "comparison" and spec["layout"] == "m1" and len(spec["items"]) == 6,
       "a 6-item run drafts a comparison card: " + rr.stdout + rr.stderr)
    sys.path.insert(0, SK)
    os.environ["REA_NOW"] = "2026-12-01"
    import post_card as PC  # noqa: E402
    c = PC.Card(g)
    vs = c.versus_card({"items": ["novita", "runpod-community"], "rows": ["price_hr", "spot_hr", "storage", "hours100"]})
    lit_a = sum(1 for x in vs["rows"] if x["w"] == "a")
    lit_b = sum(1 for x in vs["rows"] if x["w"] == "b")
    ok(not c.errors and (vs["score"]["a"], vs["score"]["b"]) == (lit_a, lit_b) == (1, 1),
       "versus: the lit rows match the score (1 : 1): %s %s" % (vs.get("score"), c.errors))
    ok([x["w"] for x in vs["rows"]] == ["a", "", "b", ""], "lone interruptible value and the 100-hour row are not lit: %s" % [x["w"] for x in vs["rows"]])
    ok(vs["a"]["win"] is True and vs["a"]["tag"] == "Cheaper" and vs["b"]["win"] is False, "versus corners: the cheaper one is tagged")
    c = PC.Card(g)
    cm = c.comparison_card({"rows": ["price_hr", "storage"]}, None, 3)
    ok(not c.errors and cm["n"] == 3 and [x["rank"] for x in cm["items"]] == [1, 2, 3] and cm["items"][0]["tag"] == "Cheapest",
       "comparison --top 3")
    ok([x["best"] for x in cm["items"][0]["cells"]] == [True, False] and cm["items"][1]["cells"][1]["best"],
       "best of each column among the 3 on the card")
    c = PC.Card(g)
    c.versus_card({"items": ["novita"]})
    ok(any("exactly 2 items" in e for e in c.errors), "versus refuses one item")
    c = PC.Card(g)
    c.comparison_card({"items": ["novita", "salad"]})
    ok(any("3 to 6 items" in e for e in c.errors), "comparison refuses 2 items")
    c = PC.Card(g)
    c.comparison_card({"items": ["novita", "nope", "salad"]})
    ok(any("not in compare.json" in e for e in c.errors), "unknown item refused")
    c = PC.Card(g)
    c.comparison_card({"verdict": {"n": "{best_value}", "label": "**{best}** wins {foo}"}}, None, 4)
    ok(any("{foo}" in e for e in c.errors), "an unknown placeholder stops the card")
    tie_dir = os.path.join(work, "vs-tie")
    save(os.path.join(tie_dir, "compare.json"), small([0.34, 0.342]))
    c = PC.Card(tie_dir)
    c.versus_card({"verdict": {"n": "{gap}", "label": "**{winner}** is cheaper"}})
    ok(any("{winner}" in e for e in c.errors), "a tie has no {winner}: the card says it another way")
    rr = run("post_card.py", [g, "--pick", "novita,runpod-community", "--check"])
    ok(rr.returncode == 0 and "versus" in rr.stdout, "--pick of 2 makes a versus card: " + rr.stdout + rr.stderr)

    # 7. PNGs: every new layout at 1080 x 1350, and the lab samples are post_card.py's own
    out = os.path.join(work, "cards")
    rr = run("post_card.py", [g, "--type", "comparison", "--top", "5", "--layout", "all", "--skin", "cobalt", "--out", out])
    ok(rr.returncode == 0 and all(png_size(os.path.join(out, "cobalt-m%d.png" % i)) == (1080, 1350) for i in range(1, 5)),
       "m1-m4 PNGs (5 items): " + rr.stdout[-600:] + rr.stderr[-300:])
    rr = run("post_card.py", [g, "--type", "versus", "--pick", "novita,salad", "--layout", "all", "--skin", "paper", "--out", out])
    ok(rr.returncode == 0 and all(png_size(os.path.join(out, "paper-v%d.png" % i)) == (1080, 1350) for i in range(1, 5)),
       "v1-v4 PNGs: " + rr.stdout[-600:] + rr.stderr[-300:])
    a = copy_fixture(ACC, os.path.join(work, "acc-long"))
    rr = run("post_card.py", [a, "--type", "comparison", "--layout", "all", "--skin", "glass", "--out", os.path.join(work, "cards-long")])
    ok(rr.returncode == 0, "long handles fit on m1-m4: " + rr.stdout[-600:] + rr.stderr[-300:])
    rr = subprocess.run([sys.executable, os.path.join(HERE, "make_compare_samples.py"), "--check"], capture_output=True, text=True, env=ENV)
    ok(rr.returncode == 0, "the lab's samples are post_card.py's current output: " + rr.stdout)
    gal = os.path.join(work, "gallery")
    rr = subprocess.run(["node", os.path.join(SK, "render_card.mjs"), "--gallery", gal, "--skins", "cobalt,warm",
                         "--layouts", "v1,v2,v3,v4,m1,m2,m3,m4", "--content", "long"], capture_output=True, text=True, env=ENV)
    lines = [json.loads(x) for x in rr.stdout.splitlines() if x.startswith("{")]
    ok(rr.returncode == 0 and len(lines) == 2 * (4 + 4 * 4), "the lab gallery: versus + comparison at 3-6 items, long text: %d cards, %s" % (
        len(lines), [x["png"] for x in lines if not x["ok"]] or rr.stderr[-300:]))

    print("compare: %d passed, %d failed" % (PASS, FAIL))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
