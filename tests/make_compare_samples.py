#!/usr/bin/env python3
"""The design lab's versus and comparison samples (templates/post/card.html), built by post_card.py itself from the two
comparison fixtures, so the lab shows exactly what the skill makes.

    python3 tests/make_compare_samples.py           write the samples into card.html (between the CMP-SAMPLES marks)
    python3 tests/make_compare_samples.py --check   exit 1 when card.html holds other samples than these

Fixtures: fixtures/compare-gpu-rtx4090 (real prices read 2026-12-01 on each provider's page, with quotes) and
fixtures/compare-accounts-long (made-up accounts with long handles: the fit test).
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SK = os.path.join(REPO, "skill", "scripts")
TEMPLATE = os.path.join(REPO, "skill", "templates", "post", "card.html")
GPU = os.path.join(HERE, "fixtures", "compare-gpu-rtx4090")
ACC = os.path.join(HERE, "fixtures", "compare-accounts-long")
os.environ["REA_NOW"] = "2026-12-01"
sys.path.insert(0, SK)
import post_card as PC  # noqa: E402

GPU_CMP = {
    "kicker": "Comparison · GPU rental", "title": "Where to rent an <b>RTX 4090</b> by the hour",
    "sub": "On-demand, 1 GPU, USD before tax. Read Dec 1, 2026 on each provider’s own pricing page.",
    "rows": ["price_hr", "spot_hr", "storage", "hours100"],
    "verdict": {"n": "{best_value}", "label": "**{best}** is the cheapest at {best_value} an hour; {worst} costs {spread} as much."},
}
GPU_VS = {
    "kicker": "Versus · RTX 4090 by the hour", "title": "<b>Novita AI</b> vs <b>RunPod</b>: the one-cent fight",
    "sub": "Both on-demand, 1 GPU, USD. Read Dec 1, 2026 on their own pricing pages.",
    "items": ["novita", "runpod-community"], "rows": ["price_hr", "spot_hr", "storage", "hours100"],
    "verdict": {"n": "{score}", "label": "**{a}** is a cent cheaper by the hour; **{b}** keeps your files for a third less. Pick by how much you store."},
}
GPU_VS_FEW = {
    "kicker": "Versus · RTX 4090 by the hour", "title": "<b>Novita AI</b> vs <b>Salad</b>",
    "sub": "On-demand and interruptible, 1 GPU, USD. Read Dec 1, 2026.",
    "items": ["novita", "salad"], "rows": ["price_hr", "spot_hr"],
    "verdict": {"n": "{score}", "label": "**{a}** is cheaper on demand; **{b}** is cheaper when the job can be stopped."},
}
ACC_CMP = {
    "kicker": "Comparison · made-up accounts, long names", "title": "Which <b>AI video creator</b> gets the most out of each post",
    "sub": "Each account against its own usual, Sep 1 – Nov 28. A hit = a post at twice its own usual or more.",
    "rows": ["hit_rate", "median", "per_follower", "best_format"],
    "verdict": {"n": "{best_value}", "label": "**{best}** turns {best_value} of its posts into hits; {worst} is {spread} lower."},
}
ACC_VS = {
    "kicker": "Versus · made-up accounts, long names", "title": "<b>@the_very_long_creator_handle</b> vs <b>@alexandra.montgomery.fitzgerald</b>",
    "sub": "Each account against its own usual, Sep 1 – Nov 28, 2026.",
    "items": ["longhandle", "alexandra"], "rows": ["hit_rate", "median", "per_follower", "best_format", "followers", "per_week"],
    "verdict": {"n": "{score}", "label": "**{winner}** hits more often ({winner_value} against {loser_value}) and wins {score} on the rows."},
}
GPU_FEW = dict(GPU_CMP, rows=["price_hr", "storage"])


def card(folder, kind, spec, top=None):
    c = PC.Card(folder)
    d = c.versus_card(spec) if kind == "versus" else c.comparison_card(spec, None, top)
    if c.errors:
        raise SystemExit("make_compare_samples: %s %s: %s" % (os.path.basename(folder), kind, "; ".join(c.errors)))
    return d


def samples():
    return {
        "versus": {"sample": card(GPU, "versus", GPU_VS), "long": card(ACC, "versus", ACC_VS), "few": card(GPU, "versus", GPU_VS_FEW)},
        "comparison": {
            "sample": dict((str(n), card(GPU, "comparison", GPU_CMP, n)) for n in (3, 4, 5, 6)),
            "long": dict((str(n), card(ACC, "comparison", ACC_CMP, n)) for n in (3, 4, 5, 6)),
            "few": dict((str(n), card(GPU, "comparison", GPU_FEW, n)) for n in (3, 4, 5, 6)),
        },
    }


MARK = re.compile(r"/\*CMP-SAMPLES\*/.*?/\*/CMP-SAMPLES\*/", re.S)


def main(argv):
    block = "/*CMP-SAMPLES*/" + json.dumps(samples(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "/*/CMP-SAMPLES*/"
    tpl = open(TEMPLATE, encoding="utf-8").read()
    if not MARK.search(tpl):
        raise SystemExit("make_compare_samples: card.html has no /*CMP-SAMPLES*/ ... /*/CMP-SAMPLES*/ block")
    if "--check" in argv:
        same = MARK.search(tpl).group(0) == block
        print("card.html samples are %s" % ("current" if same else "OLD: run tests/make_compare_samples.py"))
        return 0 if same else 1
    new = MARK.sub(lambda m: block, tpl)
    with open(TEMPLATE, "w", encoding="utf-8") as f:
        f.write(new)
    print("card.html: versus 3 samples, comparison 3 x 4 counts (%d bytes)" % len(block))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
