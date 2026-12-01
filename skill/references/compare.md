# A comparison: 2 to 6 things on the same measures

For "X vs Y", "compare A, B and C", "which is cheapest / fastest / best for …": prices, plans, GPU rental, tools, AI
models, services, products, a company's own numbers, or social accounts. It does not have to be about social media.

Out: `compare.json` (every value with its source), `compare_result.json` and `COMPARE.md` (the numbers, the ranking,
the facts a verdict may use, the sources), and a 1080 × 1350 post card: **versus** for 2 items (`v1`–`v4`),
**comparison** for 3 to 6 (`m1`–`m4`), in the 7 styles of `post.md`.

Run folder: `rea-viral/compare-<slug>/` (`compare-rtx4090-rental`, `compare-novita-vs-runpod`).

## The steps

### 1. One question

Write the one question the comparison answers. It decides the unit every value is put in:

| Question | Unit of the main measure |
|---|---|
| Where is it cheapest to rent one RTX 4090 by the hour? | USD per GPU-hour, on-demand |
| Which cloud renders my scene for the least money? | USD per 1,000 frames of the same scene (price per hour ÷ frames per hour) |
| Which AI video model is fastest? | seconds to make the same 5-second clip, same settings |
| Which of these accounts gets the most out of each post? | hit rate: posts at 2× or more of the account's own usual |

When the request does not say what "best" means ("compare GPU clouds"), the setup message proposes the question, the
items, the measures and the conditions in one message and the user answers once. Price per hour is a fair first
guess for a price question; say that it is a guess.

### 2. The items: 2 to 6

- The ones the reader would really choose between: the cheapest, the best known, the one people ask about, the
  user's own when it is one of them.
- Like for like: the same class of thing (the same GPU, the same plan level). Two tiers of one company are two items
  only when both matter (RunPod Community and RunPod Secure); then the tier is in the name.
- **Every name is unique as shown alone** ("RunPod Community", not "RunPod" twice): a card and a verdict show the
  name without its sub-line. `compare.py` refuses two items with one name.
- More than 6: keep the 6 that answer the question, or make two posts. A card holds 6 at most.

### 3. The conditions: what was held equal

Write in `conditions` what is the same for every item: the spec, the plan or tier, the billing kind (on-demand,
interruptible / spot, reserved), the region, the currency and tax, the date, and for a test the same input and
settings. A value that breaks a condition is either left out or kept with `"unlike": "<how it differs>"`: it is shown
with † and never wins its row (a minimum bid is not a fixed price; another network counts views differently).

### 4. The measures

- **The main measure** (`main`) answers the question; the items are ranked on it. It is a number with `better`
  `lower` or `higher`.
- Then what changes the decision: hidden costs (storage, data out, minimum billing, setup fees), limits,
  interruptions, speed. A card shows 4 columns (comparison) or 6 rows (versus); `compare.json` holds up to 8.
- Each measure says which way wins: `lower`, `higher` (numbers), `yes`, `no` (yes/no), `none` (shown, never a winner:
  followers, posts a week, a text like "per second").
- **One unit per measure.** A value listed in another unit is converted by the script, never by eye:
  `"convert": {"times": 30, "why": "listed per GB a day; 30-day month"}`.
- A measure made from others is computed by the script: `"derive": {"op": "divide", "of": ["price_hr", "frames_hr"],
  "times": 1000}` (cost per 1,000 frames). A measure made from ONE other (`"of": ["price_hr"], "times": 100` = 100
  render hours) is shown but does not count again in the rows won: it says the same thing as its source.

### 5. Read the values

- **The item's own page first**: the pricing page, the docs, the spec sheet. Write the day you read it (`read`) and
  the exact line you saw (`quote`): "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $0.34/hr".
- A page drawn by JavaScript: read it with a browser tool. What cannot be read is `{"v": null, "why": "could not
  read"}`, never a number from memory, a blog or a search snippet.
- A page that shows its own old date ("Last updated: July 24, 2024"): write it as the source's `"dated"`. The card then
  says the data is old; better, leave the item out.
- A marketplace (hosts set the price): say which figure you use and why, in the item's `sub`: the median of the live
  offers, or the lowest *verified* offer. A headline "from $0.07" that comes from one unverified host is not the
  price people pay.
- A "from" price, a tier, an introductory price: put it in the value's `note`; a promotion is not a list price.
- Source kinds: `list_price` (a price on the item's page), `page` (any other fact on its page), `measured` (you
  computed it from public data, e.g. the median of 64 live offers), `our_test` (your own run: keep its file),
  `user_data` (the user's numbers), `third_party` (a review or tracker: last resort), `vendor_claim` (the maker's own
  benchmark or claim: shown with *).
- Empty is said, never guessed: `{"v": null, "why": "not listed"}`.

### 6. The numbers

```
python3 SKILL_DIR/scripts/compare.py rea-viral/compare-<slug>
```

Fix every `FIX:` line and read every `note:` (old sources, missing quotes). Then read `COMPARE.md`: the table with the
best of every row in bold, the ranking with how far each item is from the best (2.3× the lowest; −57 % for a
higher-is-better measure), the rows each item wins, the facts a verdict may use, the sources.

What the script decides (so no one decides it by eye):

- the best of a row; values within 1 % of each other are a **tie** (`tie_within`, default 0.01);
- **one value alone beats nobody**: a row where only one item has a fair value has no winner;
- an `unlike` value never wins; a `vendor_claim` value is marked *;
- the ranking: fair values first, then the unlike ones, then the empty ones;
- the rows won, counted on measures that count (not `none`, not a one-source derived measure).

### 7. The card

```
python3 SKILL_DIR/scripts/post_card.py rea-viral/compare-<slug>                  # 3-6 items: comparison, m1
python3 SKILL_DIR/scripts/post_card.py rea-viral/compare-<slug> --pick a,b       # any 2 of them: versus, v1
python3 SKILL_DIR/scripts/post_card.py rea-viral/compare-<slug> --top 4 --layout m4
```

The first run writes `card.json`: the question as the title, the conditions under it, a verdict built from the facts.
Rewrite the title as the story ("**Novita AI** vs **RunPod**: the one-cent fight"), keep the line under it short (the
conditions and the day read), and say the verdict in plain words. The verdict's numbers are placeholders filled from
the items on the card: `{best}`, `{best_value}`, `{worst}`, `{worst_value}`, `{spread}`, `{count}`, `{label}`,
`{unit}`, `{tied}`; on a versus card also `{a}`, `{b}`, `{a_value}`, `{b_value}`, `{winner}`, `{loser}`,
`{winner_value}`, `{loser_value}`, `{gap}`, `{score}`. A placeholder with no value on this card (no `{winner}` when
the main measure is a tie) stops the card: say it another way.

Best, ranks and gaps on a card are of **the items on that card**: `--top 3` of a 6-item comparison compares 3.

| Layout | Pick it when |
|---|---|
| `v1` Tale of the tape (versus default) | Two corners with the main number each, a VS between them, the other rows down the middle with the winner's side marked |
| `v2` Tug of war | A close fight: every row a bar split between the two, the winner's part lit, the rows won on top |
| `v3` The duel | One giant number each (a price, a speed), up to 3 more rows beside it |
| `v4` Scoreboard | The rows decide it: the rows won big, every row with its winner lit |
| `m1` Ranked bars (comparison default) | One measure decides: 3 to 6 bars from zero, the best lit, how far each is from it |
| `m2` Table | Several measures matter: items down, up to 4 measures across, the best of each column lit |
| `m3` Tiles | Each item as its own tile: the main number and 2 more; the best tile lit (3 = a row, 4 = 2 × 2, 5 = 3 + 2, 6 = 3 × 2) |
| `m4` Podium | A ranking story: the top 3 on steps, the rest listed below |

### 8. The hand-over

The card (`post-card.png`), `COMPARE.md` (when someone asks "source?", its source list is the reply) and
`compare.json`. A comparison run sends nothing to a planner connector unless the user asks.

## The rules of a fair comparison

1. **The same conditions for every item**, written down. What breaks them is left out or marked † and never wins.
2. **Every value has a source and the day it was read.** The card prints the day; data over 30 days old
   (`max_age_days`) gets a badge. Prices change: read them again before posting.
3. **No arithmetic by eye**: conversions, derived measures, ties, gaps, ranks and scores come from `compare.py`.
4. **The verdict follows the numbers.** A split result says who wins what ("cheaper by the hour; storage costs a
   third less at the other"); a winner is named only where the numbers name one.
5. **Empty is said** ("Not listed", "could not read"), never filled from memory.
6. **The maker's own figures are marked** (*), and a disclosure goes on the card when the user makes one of the
   items: `"disclosure": "We make GreenLight Dash"`.
7. **Names as plain text.** No logos, colours or page design of the companies compared: the card is in the skill's
   own styles.

## Accounts: a comparison from account runs

```
python3 SKILL_DIR/scripts/compare.py rea-viral/compare-<slug> --from-runs rea-viral/x-a rea-viral/x-b rea-viral/x-c
```

Writes `compare.json` from 2 to 6 account runs (`analysis.json`, `radar.json`): **hit rate** as the main measure (posts
at 2× or more of the account's own usual: a big account does not win by size), median views, views per follower, the
best format's lift, and followers and posts a week (shown, never a winner). Accounts on different networks: their
views are marked † (each network counts views its own way). Every value's source is the run's own `analysis.json`.

## `compare.json`

```json
{
  "schema": "rea-viral/compare@1",
  "question": "Where is it cheapest to rent one RTX 4090 by the hour?",
  "subject": "RTX 4090 cloud rental",
  "conditions": "1× RTX 4090, on-demand (not interruptible), the lowest listed price, USD before tax",
  "as_of": "2026-12-01",
  "currency": "$",
  "item_word": "Provider",
  "main": "price_hr",
  "metrics": [
    {"id": "price_hr", "label": "On-demand price", "unit": "per hour", "format": "money", "better": "lower"},
    {"id": "storage", "label": "Storage", "unit": "per GB a month", "format": "money", "better": "lower"},
    {"id": "hours100", "label": "100 render hours", "format": "money", "better": "lower",
     "derive": {"op": "multiply", "of": ["price_hr"], "times": 100}}
  ],
  "items": [
    {"id": "novita", "name": "Novita AI", "sub": "On-demand instance", "url": "https://novita.ai/pricing?gpu=1",
     "values": {"price_hr": {"v": 0.33, "source": "novita-od"},
                "storage": {"v": 0.005, "source": "novita-disk", "convert": {"times": 30, "why": "listed per GB a day; 30-day month"}}}},
    {"id": "salad", "name": "Salad", "sub": "High priority · home PCs",
     "values": {"price_hr": {"v": 0.44, "source": "salad", "note": "a node can still drop"},
                "storage": {"v": null, "why": "not listed"}}}
  ],
  "sources": [
    {"id": "novita-od", "kind": "list_price", "url": "https://novita.ai/pricing?gpu=1", "read": "2026-12-01",
     "quote": "1x RTX 4090 24GB ... On-Demand | 1x GPU | $0.33/hr"},
    {"id": "novita-disk", "kind": "list_price", "url": "https://novita.ai/pricing?gpu=1", "read": "2026-12-01",
     "quote": "Volume Disk ... Unit price: $0.005/GB/day"},
    {"id": "salad", "kind": "list_price", "url": "https://salad.com/pricing/", "read": "2026-12-01",
     "quote": "RTX 4090 | 24 GB | $0.440 | $0.347 | $0.253 | $0.160"}
  ]
}
```

| Field | What it holds |
|---|---|
| `question`, `conditions` | Required: the one question; what was held equal |
| `subject`, `as_of`, `item_word` | A short name for the kicker; the day the data stands for; the word for an item on the card (Provider, Model, Account) |
| `currency` | `$` (default), `€`, `£`, or a code (`USD` prints after the number) |
| `tie_within`, `max_age_days` | 0.01 and 30 by default |
| `disclosure` | When the user makes one of the items |
| `metrics[]` | `id`, `label`, `unit`, `format` (`money`, `number`, `percent` (31 means 31 %), `compact` (12.1K), `x` (2.3×), `duration` (seconds), `yes_no`, `text`), `better`, optional `decimals`, `gap` (`x` or `percent`), `derive`, `win_word` (the winner's tag: "Faster") |
| `items[]` | `id`, `name` (unique), `sub`, `url`, `values` = one entry per measure that is not derived |
| a value | `{"v": number / true / false / words, "source": "<id>"}` + optional `note`, `unlike`, `convert`; empty: `{"v": null, "why": "..."}` |
| `sources[]` | `id`, `kind`, `url` or `file`, `read` (YYYY-MM-DD), `quote`, optional `dated` (the page's own date), `note` |

The real run behind the lab's sample cards: `fixtures/compare-gpu-rtx4090/compare.json` in the repo's tests (six RTX
4090 offers read on 2026-12-01, each with its page and the line seen).
