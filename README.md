# REA Viral

**Reverse engineer what goes viral: what worked for an account and what did not, why a post blew up, which formats
and hooks work now in a niche, and how to make the format yourself. Plus fair, sourced comparisons of anything, made
into versus and comparison post cards, and ready-to-host creator links pages.**

REA Viral is an agent skill: written instructions plus small Python scripts that an AI agent follows. You ask your
agent a question about social media content; it reads public posts with whatever reading tools it has, measures each
post against its own creator's usual, watches the videos that matter, and hands you a report you open in a browser,
plus the files behind it. YouTube Shorts, TikTok, Instagram, X, Threads and LinkedIn. It never asks you for a key or a
password, and it posts nothing.

## Six ways in

There is no menu. The skill picks the way from what you wrote; when it cannot tell, it asks one line, an account
first.

| You give | It answers | What comes out |
|---|---|---|
| **An account** (the main way): a handle or a profile link | What worked and what did not, and why it grows | The **Account report**: its formats (its Format map) and the ones that sit under its usual or fade, its flops and what the watched ones show, how it writes (a voice sheet) and what sinks in its words, how it runs its comments, which posts brought followers (measured from counts, or estimated and never written as a count), the plays |
| **A post**: one link | Why this one worked against its own creator's usual | The **Post report**: the post beside its creator's usual (from how many posts), what in it sits under that usual, its words taken apart, whether the creator repeats the format and whether it lifts each time, its recipe |
| **A niche**: a few words or tags, a list of accounts, or "what works now in X" (or "is `<topic>` still worth posting?") | Which video formats and hooks work now across many creators, or whether a rising topic is still worth posting | The **Niche report**: the formats of the niche (each by how many creators use it and how far it lifts them, rising or fading), which fade, a gallery of the formats with the posts that prove each, the posts that beat their own creator's usual, the hooks the winning posts open with, who to watch, a recipe per format — plus an optional **Topic check** verdict (48h saturation, 6h momentum, lateness, `TOPIC.md`, and `r6` card) |
| **Words only**: "how do they write", "what hooks work in X", or a draft | How an account or a niche writes | A voice sheet or the niche's hooks; drafts in that voice, each checked; your own draft checked against general craft |
| **A comparison**: "X vs Y", "compare A, B and C", "which is cheapest": prices, plans, GPU rental, tools, models, a company's numbers, or accounts | Which is best on the measure that answers the question, by how much, and what else differs | `COMPARE.md` (the table, the ranking, every value's source and the day it was read) and a post card: **versus** for 2 items (`v1`–`v4`), **comparison** for 3 to 6 (`m1`–`m4`) |
| **A links page**: "make me a links page from my latest videos", "link-in-bio page" | Turns your latest videos, bonus packs & promo codes, or video instruction guides into a ready-to-host kinetic page | Standalone single-file `links.html` (**3 variants × 3 glow color schemes × 5 floating element styles**, zero build step) |

## What comes out

Each run writes a folder `rea-viral/<the run>/` beside your own files:

- **`report.html`**: the report, one HTML file that opens anywhere, with what worked beside what did not. The pictures
  it shows (covers, the first seconds of watched videos) are small copies inside it, each linked to the original
  post; no video is embedded. It stays under 3 MB.
- **`report-light.html`**: the same report with no pictures, for a chat app that passes a page as text.
- **`ACCOUNT.md`, `POST.md`, `NICHE.md`, `TOPIC.md` or `GROWTH.md`**: the same findings for agents, in layers (the answer, where
  each answer is, the detail). Growth mode ("REA Viral: why is @handle growing") adds `GROWTH.md`, a "Why it grows"
  block with mechanisms, what doesn't move, what to copy, a ready-to-paste reply draft, and `post-card.png`.
- **`post-card.png` and `post-card.html`** (`post_card.py`): a 1080 × 1350 shareable card for every report type
  (**30 layouts across 11 report types × 7 styles**).
- **A comparison** writes `compare.json` (every value with its source), `compare_result.json` and `COMPARE.md` (the
  numbers, the ranking, the facts a verdict may use, the sources) in `rea-viral/compare-<slug>/`.
- **The data files** the numbers come from (`analysis.json`, `radar.json`, `trends.json`, `writing.json`, …), a recipe
  per format (`formats/<id>.md`), and the voice sheet or the niche's hooks.
- **The planner files**: `report_record.json` (the report's record), `brief.json` (its short view: the answer, a few
  numbers, what worked, what did not, the plays) and `radar_rows.json` (its formats as rows).

## How it stays honest

- **A trend is a post that beats its own creator's usual**, never the biggest number. A small creator's post at five
  times its usual outranks a big creator's ordinary post with more views.
- **What did not work is said beside what worked**, under the same rules: the formats under the usual or fading, the
  flops (a flop shows what was there, never on its own why it flopped), the words that sink.
- **A format of a niche needs 3 creators or more.** What one creator does is that creator's habit, shown and marked.
- **Scripts do every number.** Every claim is labelled MEASURED (a script computed it), SEEN (a frame, comment or row
  shows it, linked) or INFERRED (reasoned, with the basis written). "Not enough data" is said when it is true.
- **It watches the videos**: cuts, the first three seconds frame by frame, words per minute, the words on screen; only
  a post's own video, never the video of a post it quotes.
- **Nothing of another creator is copied.** Covers and frame sheets are small pictures linked to the original post,
  and a remake uses your footage, face and words only.
- **No data provider is built in.** The agent uses the data tools it already has, free readers first, reads a paid
  tool's price before calling it, and stops at your spend ceiling. `skill/scripts/readers/ytdlp_reader.py` is one free
  example reader (YouTube).

## What it does not read

Each report lists, under "Not read", what its own run could not read, from what happened in that run:

- **Follower history**: no free source gives daily follower counts, so which posts brought followers is estimated
  from signals ("likely brought followers"), never a count, unless you connect one or let Watch collect counts.
- **Thread continuations**: when a reader gives only a thread's first part, the report says "thread: first part only"
  and never judges its length or its ask from that part.
- **Speech in videos without subtitles**: words per minute is "not measured", never 0; a local speech-to-text tool
  can add the words (optional, free, on your machine).
- **Carousel slides**: read by their cover unless the slides are saved.
- **Prolific creators**: read as a sample spread over their recent posts, and named as sampled.
- **Videos that are not the post's own**: a quote's video belongs to the post it quotes; a row that does not say whose
  video it is is not watched, and the report says so.
- **Replies**: left out of every number and counted; the account's own replies are folded into their post.
- **Covers or accounts that cannot be had**: a cover that refuses (403, 429) stays "not read" with its status; a seed
  account that is not found or posted nothing in the window is named, never guessed.

## Install

The skill is the folder `skill/`. Copy it where your agent looks for skills:

```bash
# Claude Code
mkdir -p ~/.claude/skills && cp -R skill ~/.claude/skills/rea-viral
# Codex and other agents that read ~/.agents/skills
mkdir -p ~/.agents/skills && cp -R skill ~/.agents/skills/rea-viral
```

In a chat app that takes skills as uploads, zip the `skill` folder and upload the zip. Then ask, for example:
"REA Viral: why is @<account> growing", "Why does @<account> grow on TikTok, and what doesn't work for it?",
"Why did <link> blow up?", or "What works now in AI video editing on YouTube Shorts?"

## Post cards (1080 × 1350)

Turn any REA Viral run — growth teardown, niche report, topic check, post review, format recipe, plain account run,
draft check, voice sheet, comment playbook, compare two, or a comparison of any data — into a shareable 4:5 PNG card for
X, Threads and Instagram: **30 layouts across 11 report types** (`t1`–`t5`, `r1`–`r6`, `p1`–`p3`, `f1`–`f2`, `a1`–`a2`,
`d1`, `w1`, `c1`, `x1`, versus `v1`–`v4`, comparison `m1`–`m4` for 3 to 6 items) in **7 styles** (`cobalt` default, `redword`, `night`, `holo`, `paper`, `warm`, `glass`), with real numbers
filled from the run's files, verbatim quote checks, and automatic text fitting.

- **Interactive design lab (all 30 layouts × 7 styles; opens on the versus and comparison cards at 3, 4, 5 and 6 items):**
  [Open live preview](https://raw.githack.com/wpsoul/rea-viral/main/skill/templates/post/card.html) ·
  local file: [skill/templates/post/card.html](skill/templates/post/card.html) (double-click to preview offline; fonts
  and icons are bundled inside).
- **Generate from a run:** `python3 skill/scripts/post_card.py <run folder> --layout t1 --skin cobalt` (details in
  [skill/references/post.md](skill/references/post.md)). A comparison: `python3 skill/scripts/compare.py <folder>`, then
  `post_card.py <folder>` (versus with `--pick a,b`, comparison with `--top N`; the method in
  [skill/references/compare.md](skill/references/compare.md)).

## Creator links pages

Turn your own latest videos (fetched from YouTube/social profiles or pasted directly), downloadable bonus packs &
copyable promo codes, or video instruction guides into a standalone dark kinetic HTML link-in-bio page — ready to open
locally or drop straight onto Cloudflare Pages, Netlify, or GitHub Pages with zero build step.

- **3 content variants:** `video` (Video Showcase with hero loop, filterable carousel, cinema lightbox & tossed link pills),
  `bonuses` (Links for Bonuses with timestamp jump chips, copyable promo codes & preview clips), and `instructions`
  (Instructions List opening a scrollable video + step-by-step guide modal with copyable snippets).
- **3 glow color schemes:** `cyan` (Electric Cyan), `mint` (Mint Studio), `ember` (Solar Ember) — plus custom brand theme overrides.
- **5 floating element styles over a reactive Dot Grid (draggable physics + Vibe mode):** `glass` (Glass Tiles), `tags`
  (Video Tags), `keys` (Keyframes), `frames` (Mini Frames using your video covers), and `caps` (3D Keycaps).
- **Interactive design lab (preview all 3 variants × 3 color schemes × 5 floating styles side by side on Desktop & Phone):**
  [Open live preview](https://raw.githack.com/wpsoul/rea-viral/main/skill/templates/links/index.html) ·
  [Bonuses + Ember + Glass preset](https://raw.githack.com/wpsoul/rea-viral/main/skill/templates/links/index.html#v=bonuses&float=glass&theme=ember) ·
  local file: [skill/templates/links/index.html](skill/templates/links/index.html) (double-click to preview offline).
- **Ask your agent:** `"Make me a links page from my latest videos (Ember theme, Glass Tiles)"` or generate via CLI:
  `python3 skill/scripts/links_page.py rea-viral/links-demo --from-run <account run> --variant video --theme ember --float glass`
  (full schema & options in [skill/references/links.md](skill/references/links.md)).

## What it needs

| Need | For | Without it |
|---|---|---|
| Python 3.8+ (standard library only) | All the numbers, the reports, Watch | Required |
| A way to read posts: a social data connector in your agent, or `yt-dlp` for YouTube | The posts | The skill says what is missing and what it costs in depth; it never asks for a key |
| `ffmpeg` | Cutting and measuring videos, the covers sheet, the small pictures in the report | Covers and captions only; videos are marked "not read"; the report keeps only pictures that are already small |
| `yt-dlp` | Free YouTube reading (hashtag pages, search, channels), video and subtitle downloads | Use your data connector's links |
| Node 18+, Playwright, Chrome or Edge | The Basic way to make a format, and post card PNGs | Use another way; `post_card.py --html-only` still builds the standalone card HTML |
| The HyperFrames agent skills | The HyperFrames way to make a format | Use GreenLight Motion or Basic |
| A planner connector (optional) | Keeping the reports, the formats and the trends in your planner | The files are the hand-over |

## Making a format

After the report the skill asks once whether you want to make one of the formats with your own content, only when a
format's recipe has beats from watched videos. Every result is checked against the recipe's timing
(`remake_check.py`).

- **Basic**: an HTML page rendered to MP4 in a headless browser, frame by frame. The page stays, to change and render
  again.
- **Standard**: an editable video project, your pick of two: [GreenLight Motion](https://www.npmjs.com/package/greenlight-motion) (the open [GreenLight Motion Engine](https://github.com/wpsoul/greenlight-motion-engine); also a chat connector at `https://mcp.greenlightdash.pro/motion`) (a page
  with options and a Render button; the project also opens in GreenLight Dash) or HyperFrames (HTML scenes, with its
  own agent skills and preview).
- **Advanced**: [GreenLight Dash](https://greenlightdash.pro/)'s Rebuild by Style (PRO): the reference post's style
  studied frame by frame and rebuilt for your product. The skill only checks whether the app is running on your
  computer and writes a brief for it; it never starts the app.

## With a planner connector

The skill knows a planner connector by its tools, not by its name, and works the same without one. The example is
**GreenLight Pulse**, a planner your agent works in: it keeps the reports, the saved formats (its Format Radar), the
trends, your drafts and your posting plan, and shows them on a page inside the chat.

- **The connector:** `https://mcp.greenlightdash.pro/pulse`. Add this address as a custom connector in Claude or
  ChatGPT (their connector settings, "Add custom connector"), then ask your agent to open Pulse. Looking around needs
  no sign-in; the first thing you save asks you to sign in with Google, and everything is kept in a folder of your own
  Google Drive, not on our server.
- **The app:** [GreenLight Dash](https://greenlightdash.pro/) has the same Pulse built in, with Format Radar and
  Reports, and stays in step with the chat planner.

What the skill hands to it:

| A tool that | Pulse's tool | What the skill sends |
|---|---|---|
| keeps a report | `save_report` | `report_record.json` (with its brief) and the page: in a chat app the light page as text, with a local planner the full `report.html` by path |
| keeps saved formats | `save_formats` (its Format Radar tab, Saved) | `radar_rows.json`: a niche's formats with 3 creators or more, an account's strongest format, a post's own format |
| keeps trends | `save_trends` | a niche run's `planner_rows.json` |
| adds a post draft | `add_post` | drafts that passed `draft_check.py`, as drafts, never scheduled or posted |

A tool the connector does not have is skipped and its file stays the hand-over. Nothing of yours is sent anywhere
else.

## Files

```
skill/SKILL.md          the map: pick the way in, the rules, the shared steps (start here)
skill/references/       account-run, post-run, niche (incl. Topic check), writing (hooks and words only), data shape,
                        connections, numbers, deep read, comments, radar (one account's Format map, the formats of a
                        niche), hand-over (the reports, what did not work, the planner files), growth (why an account
                        grows + post-card.png), compare (a comparison: sourced values, versus and comparison cards), post
                        (1080 × 1350 post cards: 30 layouts × 7 styles), links (creator links pages: 3 variants × 3 glow
                        themes × 5 floating styles), remake, watch
skill/scripts/          validate, analyze, post_probe, trends, topic_check, video_probe, covers_sheet, comment_tactics,
                        text_probe, draft_check, formats_check, radar, growth, compare, post_card, render_card.mjs,
                        links_page, build_report (+ report_post, report_niche, page_kit, brief, hand_over), ledger,
                        watch, render_page.mjs, remake_check, check_app, readers/ytdlp_reader, readers/x_windows
skill/data/             writing-words.json and growth-words.json: the word lists (English today; files to extend and
                        translate)
skill/templates/        basic-format.html (Basic page to start from), post/card.html (+ bundled OFL fonts and glass
                        icons: 30 post card layouts × 7 styles, also an interactive preview lab), links/ (+ interactive
                        Links Template Lab: 3 variants × 3 glow themes × 5 floating element styles)
tests/                  the test suite and its made-up data
OVERVIEW.md             the two-minute read
```

## Running the tests

The tests use made-up accounts, niches and posts with planted answers, and check that the scripts find exactly
those answers, that every report page opens alone in a browser at desktop and phone width with no error, and that
the planner files fit each other.

```bash
npm install --prefix tests                      # Playwright, for the pages and the Basic renderer
npx --prefix tests playwright install chromium
tests/run_all.sh                                # needs Python 3.8+, ffmpeg and ffprobe, Node 18+
```

`REA_PLAYWRIGHT=<a playwright folder>` uses a Playwright you already have. Google Chrome adds the MP4 render check.
With the GreenLight Pulse connector's source at hand, `PULSE_MODEL=<its model.mjs>` also checks every planner row and
record against the connector's own model; without it that part says it is skipped.

## Status

0.7.0 (2026-12-08): **creator links page generator & interactive lab** (`skill/references/links.md`, `links_page.py`,
`skill/templates/links/`): turn your latest videos, downloadable bonus packs & promo codes, or video instruction guides
into a standalone single-file kinetic HTML page — **3 variants** (`video`, `bonuses`, `instructions`) × **3 glow color
schemes** (`cyan`, `mint`, `ember`, plus custom theme support) × **5 floating styles** (`glass`, `tags`, `keys`,
`frames`, `caps`), reactive Dot Grid, Vibe mode, cinema video modal (supports local MP4, YouTube & Vimeo embeds, and
social platform links), one-click promo/snippet copy, and `--from-run` / `--all-themes` / `--inline-posters` CLI
options. Plus the full interactive desktop + mobile preview lab (`skill/templates/links/index.html`). New tests:
`tests/test_links_page.py`, `tests/verify_links.mjs`.

0.6.0 (2026-12-01): **a comparison, the fifth way in** (`skill/references/compare.md`, `compare.py`): 2 to 6 things on
the same measures, any data, not only social accounts (prices, plans, GPU rental, tools, models, a company's numbers;
accounts through `--from-runs`). The method: one question that sets the unit, like-for-like items with unique names,
the conditions written down, which way each measure wins, every value read on the item's own page with the day and the
exact line seen, empty said as empty. The script converts units, derives measures, finds the best of each row (ties
within 1 %, one value alone beats nobody, a value that is not like for like is marked † and never wins, a vendor's own
figure is marked *), ranks, counts the rows won, flags old sources, and writes `COMPARE.md` with the sources.
**8 new post-card layouts in the 7 styles**: versus `v1` Tale of the tape, `v2` Tug of war, `v3` The duel, `v4`
Scoreboard; comparison `m1` Ranked bars, `m2` Table, `m3` Tiles, `m4` Podium, each fitting 3 to 6 items (a new grow
step fills the card when there are few). The lab opens on them; its sample is a real run: six RTX 4090 rental offers
read on 2026-12-01 on each provider's own pricing page (`tests/fixtures/compare-gpu-rtx4090`). New tests:
`tests/test_compare.py`.

0.5.1 (2026-11-26): **Niche Topic Check workflow, 22 post-card templates (9 report types × 7 styles), and 12 field bug
fixes**:

- **Niche Topic Check (`topic_check.py`):** answers "is `<topic>` still worth posting?" from cheap search windows —
  48h saturation (including large-account 100K+ breakouts), 6h vs prior-6h momentum, lateness since the first 100K+
  post, `sampled` honesty caveat, plain 1-line verdict, `TOPIC.md`, standalone `report.html` or embedded `#topic-check`
  block in Niche reports, and the `r6` post card.
- **22 post-card layouts across 9 report types × 7 styles** (`post_card.py` + `templates/post/card.html` interactive
  lab): adds `p1`–`p3` (Post review), `f1`–`f2` (Format recipe), `a1`–`a2` (Account without growth), `d1` (Draft check
  with enforced `ESTIMATE` badge), `w1` (Writing & voice), `c1` (Comment tactics), `x1` (Compare two formats or
  accounts), and `r6` (Topic check), with open-canvas hairline lists and refined `600`-weight Cobalt typography.
- **Growth mode reply card & generic handle:** `growth.md` explicitly renders `post-card.png` (`t1`, `cobalt`) to
  attach to the reply draft, and `REPLY_LAST` uses generic `@handle`.
- **Fresh breakout scoring:** posts under the settling window (3d on X/Threads, 7d elsewhere) are scored against the
  settled baseline (`status: "fresh"`, marked `"fresh / still growing"`, eligible for partial measured follower
  attribution at `>= 6h`) while staying out of baselines and flops so immature counts cannot skew medians.
- **Field fixes:** `video_probe.py` subtitle parsing & embedded subtitle extraction + optional `--transcribe` + safe
  `--not-read`; `covers_sheet.py` exact tile-cell RGB verification; `trends.py` & `post_probe.py` `suspect_reach`
  warnings (`>= 1000×` followers); `readers/x_windows.py` `end_time` date-window fallback when X pagination stops
  empty; `post_card.py` `:x` integer rounding `>= 10×`, safe `<b>`/`<mark>` rendering, `@handle`-with-digits exemption,
  clean `t2` unit subtitle layout; `basic-format.html` `"Overused"` corner fix.

0.5.0 (2026-11-26): **growth mode** ("REA Viral: why is @handle growing"), **Study view** for formats, and **1080 × 1350
post cards** (`post_card.py` + `render_card.mjs` + `templates/post/card.html`):

- **Growth mode (`growth.py`):** measures posting cadence and its change point, view concentration, crowd calls, who
  reposted and tagged-account reposts, replies to others (marked as a sample), quote speed on big posts, and what the
  weakest format lacks; fills `{key}` placeholders in `findings.json#growth` and checks the ready-to-paste reply draft.
- **Study view:** Account and Niche reports show every format (including few-post formats and unformatted posts) in one
  interactive Study view with post dots, tiles and side-by-side comparison.
- **Post cards (`post_card.py`):** 10 layouts (5 account teardowns `t1`–`t5`, 5 niche reports `r1`–`r5`) in 7 styles
  (`cobalt` default, `redword`, `night`, `holo`, `paper`, `warm`, `glass`), bundled OFL fonts and glass icons, strict
  placeholder/quote/pronoun/threshold checks, and automatic text fitting. Also includes the 0.4.3 fixes
  (`video_probe.py --not-read` preserves read videos; `analyze.py` flags suspect reach >= 1000× followers).

0.4.2 (2026-11-23): every table in the reports reads on a phone (checked at 390 and 360 px) with no sideways
scroll: each row stacks under its column names, nothing is dropped; the desktop page is unchanged.

0.4.1 (2026-11-23): fixes from a real run on an X niche. Fixed in 0.4.1:

- **Every cover is on the sheet.** With several hundred covers in mixed files (JPEG and PNG, some see-through) only
  the last ones showed; now the covers go on numbered sheets of 50, each sheet is checked against its tiles, and the
  run prints "drew N of M on K sheets".
- **Only a post's own video is watched.** Text posts, pictures and carousels are no longer sent to the video
  downloader, a quote post is never described from the video it quotes (new column `own_media`), and a video the
  downloader cannot find is marked "not read" while the run goes on.
- **Covers are fetched like a browser**, so picture servers that refuse scripts (403) give them; what still refuses is
  kept as "not read" with its status.
- **The format map's names stay inside the chart**, clear of each other and of the bubbles, on a phone too; each
  bubble has a number, and a name with no room is listed by its number.
- **Corner names describe position only.** The corner "Fading" is now "Overused" (used a lot, lifting little);
  rising, steady and fading are only the direction, everywhere. Older run folders are read in the new words.
- **Replies are not posts**: left out of the numbers and counted; the account's own replies join their post.
- **"Let's connect" is not a name**: contractions no longer count as an opening with a name.
- **No speech rate without subtitles** is said as "not measured", never read as 0.
- **Seed accounts are checked first**: one that is not found or posted nothing in the window is named and counted
  nowhere.
- **A new check of your format grouping** (`formats_check.py`): what each format takes, the posts two formats both
  take, the posts in none with the openers they repeat, and examples that do not fit.
- **Each report says what its run did not read**, from what happened (above), and a niche run says why it gives no
  voice sheet and how to get one.

Tested with 131 tests on made-up data with planted answers (19 new ones for these cases, among them a sheet of 305
covers in three kinds of file, a stand-in picture server that refuses scripts, and a crowded chart of five long
names), plus every report page opened in a browser at desktop and phone width.

0.4.0 (2026-11-19): one account is the main way in, and every run ends in a report: the Account report, the Post
report or the Niche report. Every report has a part of its own for what did not work, beside what worked, measured by
the scripts and read by the agent. The report is one file that opens alone, with a light copy beside it, and every
build writes the files a planner connector takes. Tested on made-up data with planted answers (112 tests in this
repository, every page opened alone in a browser). Earlier versions were also tried on real public data read free (a
YouTube Shorts niche, one of its Shorts, Duolingo's YouTube Shorts and an X account); those rows are not in this
repository.

Not proven yet:

- Saving into a real planner connector: the files match the shape agreed for Pulse's report and format tools, and no
  live planner was called.
- TikTok, Instagram, Threads and LinkedIn with a live paid data source (no paid call was made).
- A Standard remake made with HyperFrames end to end (the hand-off is written from HyperFrames' own instructions).
- Whether a format found rising this month keeps rising: that needs the same niche read again in a few weeks.

## Licence

Apache License 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE). REA Viral is part of the REA family started by
morluto's REA (Reverse Engineer Anything), with rea-video and rea-growth.
