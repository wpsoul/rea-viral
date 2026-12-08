# Creator links page: videos, bonuses & instructions in one kinetic HTML file

Turn a creator's latest videos, downloadable bonus packs & promo codes, or step-by-step video guides into a
standalone, zero-dependency dark kinetic link-in-bio page (`links.html` — opens from `file://` or drops straight onto
Cloudflare Pages / Netlify Drop / GitHub Pages with no build step).

- **Interactive design lab (all 3 variants × 3 glow color schemes × 5 floating styles, desktop + phone side by side):**
  open `SKILL_DIR/templates/links/index.html` in any browser (live preview:
  `https://raw.githack.com/wpsoul/rea-viral/main/skill/templates/links/index.html`, or jump directly to a preset such
  as `#v=bonuses&float=glass&theme=ember`).
- **Command:**

```bash
python3 SKILL_DIR/scripts/links_page.py <folder> [--from-run <account run>] [--variant video|bonuses|instructions] \
  [--theme cyan|mint|ember] [--float glass|tags|keys|frames|caps] [--out links.html]
```

## Options: 3 variants × 3 themes × 5 floating styles

### Content variants (`--variant`)

| ID | Name | What it builds |
|---|---|---|
| `video` | **Video Showcase** (default) | Tilted looping/poster hero video + horizontal featured-videos carousel with category filters + cinema lightbox modal + tossed social/resource pill links |
| `bonuses` | **Links for Bonuses** | Walkthrough hero video + tossed bonus cards with badges, timestamp jump buttons (`▶ 00:58` seeks hero video), one-click copyable promo codes + clips strip + compact socials |
| `instructions` | **Instructions List** | Featured guide hero + filterable instruction cards opening a scrollable full guide modal (video player, numbered step points, copyable code/command snippet, pro tip, CTA, Prev/Next navigation) |

### Glow color schemes (`--theme`)

| ID | Name | Accent / Brand |
|---|---|---|
| `cyan` | **Electric Cyan** (default) | `#19D3FB` / `#2563EB` |
| `mint` | **Mint Studio** | `#57E89A` / `#059669` |
| `ember` | **Solar Ember** | `#FF8A3D` / `#E11D48` |

You can also pass `customTheme` (`accent`, `brand`, `skyMid`, `glow`, optional `chipPalette`) in `links.json` to match
any brand palette.

### Floating background elements (`--float`)

| ID | Style | Look |
|---|---|---|
| `glass` | **Glass Tiles** (default) | Frosted dark-glass squircles with cinema & 3D line icons that morph & color-match on card hover |
| `tags` | **Video Tags** | Micro-capsules (`4K RAW`, `REC`, `60 FPS`, `3D RIG`, `LUT`, `SFX`, … — customizable via `floatTags`) |
| `keys` | **Keyframes** | Motion-design keyframe diamonds, glowing rings, stars, and play prisms |
| `frames` | **Mini Frames** | Drifting miniature video thumbnails with timecodes (`floatFrames` or collected automatically from your video posters; falls back to `glass` if no posters exist) |
| `caps` | **Keycaps** | Tactile 3D editor keycaps (`▶`, `⌘`, `K`, `J`, `L`, `✂`, … — customizable via `floatCaps`) |

All variants include the reactive cursor dot grid, drag-and-throw physics on floating items, optional **Vibe** mode
(conic spinning beams, faster floating physics, floating Now Playing pill + gentle WebAudio synth groove; hide via
`brand.showVibe: false`), and mobile-first responsive layout.

## Workflow: build a creator links page

1. **Gather the creator's own videos and links.**
   Use the user's own account only (never impersonate another creator without their permission):
   - From an existing account run folder: pass `--from-run <run folder>`.
   - From YouTube for free (when no account folder exists yet):
     ```bash
     python3 SKILL_DIR/scripts/readers/ytdlp_reader.py posts rea-viral/links-<slug> https://www.youtube.com/@<handle>/videos --max 12
     ```
     (Use `/shorts` instead of `/videos` for Shorts channels, or fetch both.)
   - From a social data connector or links the user pasted directly: write `links.json` directly.
2. **Draft `links.json` (or write it directly).**
   Running `links_page.py rea-viral/links-<slug> --from-run <run>` creates `links.json` (`rea-viral/links@1`) if missing,
   populating `brand`, `hero`, `videos`, smart `filters`, `pills`, and `compactSocials`.
   - Use `--sort latest` (default) or `--sort views`, and `--max-videos N` (default `8`).
   - Edit `links.json` to customize titles, add bio/product `pills`, or switch to `bonuses` / `instructions` items.
   - Pass `--refresh-from-run` only when you intentionally want to regenerate `links.json` from `posts.csv`.
3. **Build the standalone HTML.**
   ```bash
   python3 SKILL_DIR/scripts/links_page.py rea-viral/links-<slug> --variant video --theme ember --float glass --out rea-viral/links-<slug>/links.html
   ```
   - **External video URLs work automatically:** YouTube watch/Shorts/live URLs and Vimeo URLs open as embeds inside the
     cinema modal (with a direct platform button underneath); TikTok, Instagram, X, Threads, and LinkedIn links show
     the poster with a `"Watch on <Platform> ↗"` button; local `.mp4`/`.webm`/`.mov` paths play directly in `<video>`.
   - **Posters:** local image files (`covers/*.jpg`, etc.) are automatically resized (via `ffmpeg` when > 120 KB) and
     inlined as base64 data URIs so `links.html` works alone in any folder. Pass `--inline-posters` to download and
     inline remote `http(s)` thumbnails too, or `--no-inline-posters` to keep file paths external.
   - **Preview all 3 color schemes:** add `--all-themes` to write `links-cyan.html`, `links-mint.html`, and
     `links-ember.html` into `<folder>/links-variants/`.
   - **Validate without writing HTML:** `--check`.
4. **Host anywhere (zero build step).**
   Rename `links.html` to `index.html` inside a clean deploy folder and drag-and-drop onto **Cloudflare Pages**,
   **Netlify Drop**, or **GitHub Pages**. (If your config points to local `.mp4` files instead of YouTube/external URLs,
   keep those `.mp4` files beside `index.html`.)

## `links.json` schema (`rea-viral/links@1`)

Auto-styled icon names (omit `flood`, `hoverInk`, `glow`, `chipBg`, `chipInk`, `iconColor`, `accent`, `r`, `x`, `tilt` —
`links_page.py` fills them from presets):
`youtube`, `instagram`, `x`, `tiktok`, `linkedin`, `threads`, `mail`, `github`, `discord`, `telegram`, `globe`, `link`,
`gift`, `tag`, `sparkles`, `music`, `bolt`, `rocket`, `film`, `book`, `play`.

### Variant 1: `video`

```json
{
  "schema": "rea-viral/links@1",
  "config": { "variant": "video", "theme": "cyan", "float": "glass" },
  "brand": {
    "topLine": "ALEX",
    "bottomLine": "RIVERA",
    "tagline": "Weekly 3D breakdowns, motion reels & creator tools.",
    "footerLine": "Curated by Alex Rivera",
    "copyright": "© 2026 Alex Rivera",
    "partyTrack": "Midnight Cut · Studio Synth"
  },
  "video": {
    "hero": {
      "kicker": "Latest video",
      "badge": "NEW",
      "title": "How I Built a 3D Product Film in 12 Minutes",
      "sub": "@alexrivera · 48K views",
      "cta": "Watch now",
      "duration": "08:42",
      "quality": "4K",
      "poster": "covers/hero.jpg",
      "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
      "description": "Full breakdown of the lighting rig and camera moves."
    },
    "filters": [
      { "id": "all", "label": "All" },
      { "id": "videos", "label": "Videos" },
      { "id": "shorts", "label": "Shorts 9:16" }
    ],
    "videos": [
      {
        "tag": "EP 13",
        "category": "videos",
        "format": "landscape",
        "duration": "06:18",
        "title": "Macro Camera Rigging Without Keyframe Clutter",
        "sub": "31K views · 2026-12-01",
        "poster": "covers/ep13.jpg",
        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
      }
    ],
    "pills": [
      { "label": "Subscribe on YouTube", "href": "https://youtube.com/@alexrivera", "icon": "youtube", "primary": true },
      { "label": "Follow on X", "href": "https://x.com/alexrivera", "icon": "x" },
      { "label": "Join Newsletter", "href": "https://example.com/newsletter", "icon": "mail" }
    ]
  }
}
```

### Variant 2: `bonuses`

```json
{
  "schema": "rea-viral/links@1",
  "config": { "variant": "bonuses", "theme": "ember", "float": "caps" },
  "brand": { "topLine": "CREATOR", "bottomLine": "VAULT", "tagline": "Free packs, LUTs & partner discounts." },
  "compactSocials": [
    { "label": "YouTube", "href": "https://youtube.com/@handle", "icon": "youtube" },
    { "label": "X", "href": "https://x.com/handle", "icon": "x" }
  ],
  "bonuses": {
    "hero": {
      "kicker": "Walkthrough",
      "badge": "4 PERKS",
      "title": "Every Free Project File & Code From Today's Video",
      "sub": "2 min overview",
      "cta": "Play overview",
      "duration": "02:18",
      "poster": "covers/hero.jpg",
      "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    },
    "items": [
      {
        "badge": "FREE PACK",
        "timestamp": "00:24",
        "seekSec": 24,
        "title": "6 Cinema LUTs + Project Zip",
        "desc": "Direct download · 42 MB",
        "href": "https://example.com/lut-pack",
        "icon": "gift",
        "primary": true
      },
      {
        "badge": "33% OFF",
        "timestamp": "00:58",
        "seekSec": 58,
        "title": "Pro Studio License",
        "desc": "Apply promo code at checkout",
        "code": "CREATOR33",
        "href": "https://example.com/deal",
        "icon": "tag"
      }
    ],
    "clipsHeading": "See the bonuses in action",
    "clips": []
  }
}
```

### Variant 3: `instructions`

```json
{
  "schema": "rea-viral/links@1",
  "config": { "variant": "instructions", "theme": "mint", "float": "keys" },
  "brand": { "topLine": "WORKFLOW", "bottomLine": "GUIDES", "tagline": "Step-by-step video recipes & commands." },
  "compactSocials": [
    { "label": "YouTube", "href": "https://youtube.com/@handle", "icon": "youtube" },
    { "label": "GitHub", "href": "https://github.com/handle", "icon": "github" }
  ],
  "instructions": {
    "hero": {
      "badge": "FEATURED GUIDE",
      "kicker": "Instruction spotlight",
      "title": "Export Crisp 24fps Web Loops With FFmpeg",
      "sub": "3 min read",
      "cta": "Read full guide",
      "duration": "04:10",
      "poster": "covers/hero.jpg",
      "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
      "full": {
        "intro": "Compress hero loops under 500 KB so your links page starts playing immediately on mobile.",
        "points": [
          { "heading": "1. Scale to 1280px wide", "body": "Strip audio (-an) and enable faststart for instant playback." }
        ],
        "snippet": {
          "label": "FFmpeg command",
          "code": "ffmpeg -i in.mov -vf scale=1280:-2 -c:v libx264 -crf 22 -an -movflags +faststart loop.mp4"
        },
        "tip": "Keep hero loops between 5 and 8 seconds.",
        "cta": { "label": "Open FFmpeg docs", "href": "https://ffmpeg.org/documentation.html" }
      }
    },
    "heading": "Instructions",
    "filters": [{ "id": "all", "label": "All" }],
    "items": []
  }
}
```
