#!/usr/bin/env python3
"""Creator Links Page builder: turns an account's latest videos, bonus packs & promo codes,
or video instruction guides into a standalone, zero-dependency kinetic HTML page
(3 variants x 3 glow themes x 5 floating element styles; opens anywhere, ready to host).

    python3 links_page.py <folder>
        [--variant video|bonuses|instructions]
        [--theme cyan|mint|ember]
        [--float glass|tags|keys|frames|caps]
        [--config links.json]
        [--from-run <account run folder>]
        [--refresh-from-run]
        [--max-videos 8]
        [--sort latest|views]
        [--inline-posters | --no-inline-posters]
        [--out links.html]
        [--all-themes]
        [--check]
"""
import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True  # imports leave no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import die, read_csv, read_json, save_picture, script_dir, write_json, write_text  # noqa: E402

SCHEMA = "rea-viral/links@1"
VARIANTS = ("video", "bonuses", "instructions")
THEMES = ("cyan", "mint", "ember")
FLOATS = ("glass", "tags", "keys", "frames", "caps")
TEMPLATE_DIR = os.path.join(script_dir(), "..", "templates", "links")

THEME_PRESETS = {
    "cyan": {
        "name": "Electric Cyan",
        "accent": "#19D3FB",
        "brand": "#2563EB",
        "skyMid": "rgba(27, 44, 88, 0.52)",
        "glow": "rgba(37, 99, 235, 0.78)",
        "chipPalette": ["#2563EB", "#3B82F6", "#19D3FB", "#FAFAF8"],
    },
    "mint": {
        "name": "Mint Studio",
        "accent": "#57E89A",
        "brand": "#059669",
        "skyMid": "rgba(12, 74, 52, 0.54)",
        "glow": "rgba(16, 185, 129, 0.68)",
        "chipPalette": ["#059669", "#10B981", "#57E89A", "#FAFAF8"],
    },
    "ember": {
        "name": "Solar Ember",
        "accent": "#FF8A3D",
        "brand": "#E11D48",
        "skyMid": "rgba(104, 24, 42, 0.54)",
        "glow": "rgba(225, 29, 72, 0.72)",
        "chipPalette": ["#E11D48", "#FB7185", "#FF8A3D", "#FAFAF8"],
    },
}

DEFAULT_ICON_STYLE = {
    "flood": "linear-gradient(105deg, #19D3FB, #2563EB 55%, #1D4ED8)",
    "hoverInk": "#06101F",
    "glow": "rgba(25, 211, 251, 0.58)",
    "chipBg": "#19D3FB",
    "chipInk": "#06101F",
    "iconColor": "#19D3FB",
    "accent": "#19D3FB",
}

ICON_STYLES = {
    "youtube": {
        "flood": "linear-gradient(105deg, #FF4444, #FF0000 46%, #C2001C)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(255, 0, 0, 0.62)",
        "chipBg": "#FF0000",
        "chipInk": "#FFFFFF",
        "iconColor": "#FF0000",
        "accent": "#FF4444",
    },
    "instagram": {
        "flood": "linear-gradient(60deg, #F9A03F, #F4573B 28%, #E1306C 52%, #C13584 74%, #7B3FD1)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(225, 48, 108, 0.62)",
        "chipBg": "#E1306C",
        "chipInk": "#FFFFFF",
        "iconColor": "#FF4F8B",
        "accent": "#FF4F8B",
    },
    "x": {
        "flood": "linear-gradient(105deg, #FFFFFF, #E6E6EB 55%, #B4B4BE)",
        "hoverInk": "#0A0A0A",
        "glow": "rgba(255, 255, 255, 0.45)",
        "chipBg": "#FAFAF8",
        "chipInk": "#0A0A0A",
        "iconColor": "#FAFAF8",
        "accent": "#FAFAF8",
    },
    "tiktok": {
        "flood": "linear-gradient(105deg, #25F4EE, #0F172A 48%, #FE2C55)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(254, 44, 85, 0.55)",
        "chipBg": "#FE2C55",
        "chipInk": "#FFFFFF",
        "iconColor": "#25F4EE",
        "accent": "#25F4EE",
    },
    "linkedin": {
        "flood": "linear-gradient(105deg, #38BDF8, #0A66C2 55%, #004182)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(10, 102, 194, 0.62)",
        "chipBg": "#0A66C2",
        "chipInk": "#FFFFFF",
        "iconColor": "#38BDF8",
        "accent": "#38BDF8",
    },
    "threads": {
        "flood": "linear-gradient(105deg, #FFFFFF, #D4D4DD 55%, #9494A3)",
        "hoverInk": "#0A0A0A",
        "glow": "rgba(255, 255, 255, 0.45)",
        "chipBg": "#FAFAF8",
        "chipInk": "#0A0A0A",
        "iconColor": "#FAFAF8",
        "accent": "#FAFAF8",
    },
    "mail": DEFAULT_ICON_STYLE,
    "github": {
        "flood": "linear-gradient(105deg, #F3F4F6, #9CA3AF 55%, #4B5563)",
        "hoverInk": "#0A0A0A",
        "glow": "rgba(209, 213, 219, 0.46)",
        "chipBg": "#E5E7EB",
        "chipInk": "#0A0A0A",
        "iconColor": "#F3F4F6",
        "accent": "#E5E7EB",
    },
    "discord": {
        "flood": "linear-gradient(105deg, #818CF8, #5865F2 54%, #4338CA)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(88, 101, 242, 0.6)",
        "chipBg": "#5865F2",
        "chipInk": "#FFFFFF",
        "iconColor": "#818CF8",
        "accent": "#818CF8",
    },
    "telegram": {
        "flood": "linear-gradient(105deg, #38BDF8, #2AABEE 52%, #0284C7)",
        "hoverInk": "#06101F",
        "glow": "rgba(42, 171, 238, 0.58)",
        "chipBg": "#2AABEE",
        "chipInk": "#06101F",
        "iconColor": "#38BDF8",
        "accent": "#38BDF8",
    },
    "globe": DEFAULT_ICON_STYLE,
    "link": DEFAULT_ICON_STYLE,
    "gift": {
        "flood": "linear-gradient(105deg, #57E89A, #19D3FB 52%, #2563EB)",
        "hoverInk": "#06130C",
        "glow": "rgba(25, 211, 251, 0.56)",
        "chipBg": "#19D3FB",
        "chipInk": "#06130C",
        "iconColor": "#19D3FB",
        "accent": "#19D3FB",
    },
    "tag": {
        "flood": "linear-gradient(105deg, #57E89A, #10B981 52%, #047857)",
        "hoverInk": "#05150D",
        "glow": "rgba(87, 232, 154, 0.58)",
        "chipBg": "#57E89A",
        "chipInk": "#05150D",
        "iconColor": "#57E89A",
        "accent": "#57E89A",
    },
    "sparkles": {
        "flood": "linear-gradient(105deg, #C084FC, #7C3AED 54%, #4F46E5)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(124, 58, 237, 0.62)",
        "chipBg": "#8B5CF6",
        "chipInk": "#FFFFFF",
        "iconColor": "#C084FC",
        "accent": "#C084FC",
    },
    "music": {
        "flood": "linear-gradient(105deg, #FCD34D, #F59E0B 50%, #D97706)",
        "hoverInk": "#170E02",
        "glow": "rgba(245, 158, 11, 0.56)",
        "chipBg": "#F59E0B",
        "chipInk": "#170E02",
        "iconColor": "#FBBF24",
        "accent": "#FBBF24",
    },
    "bolt": {
        "flood": "linear-gradient(105deg, #FB7185, #F43F5E 52%, #BE123C)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(244, 63, 94, 0.58)",
        "chipBg": "#F43F5E",
        "chipInk": "#FFFFFF",
        "iconColor": "#FB7185",
        "accent": "#FB7185",
    },
    "rocket": {
        "flood": "linear-gradient(105deg, #FB7185, #F43F5E 52%, #BE123C)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(244, 63, 94, 0.58)",
        "chipBg": "#F43F5E",
        "chipInk": "#FFFFFF",
        "iconColor": "#FB7185",
        "accent": "#FB7185",
    },
    "film": {
        "flood": "linear-gradient(105deg, #C084FC, #7C3AED 54%, #4F46E5)",
        "hoverInk": "#FFFFFF",
        "glow": "rgba(124, 58, 237, 0.62)",
        "chipBg": "#8B5CF6",
        "chipInk": "#FFFFFF",
        "iconColor": "#C084FC",
        "accent": "#C084FC",
    },
    "book": {
        "flood": "linear-gradient(105deg, #57E89A, #10B981 52%, #047857)",
        "hoverInk": "#05150D",
        "glow": "rgba(87, 232, 154, 0.58)",
        "chipBg": "#57E89A",
        "chipInk": "#05150D",
        "iconColor": "#57E89A",
        "accent": "#57E89A",
    },
    "play": DEFAULT_ICON_STYLE,
}

PILL_TILTS = [(-2.4, -18), (2.8, 20), (-3.1, -22), (2.3, 18), (-1.9, -10)]
BONUS_TILTS = [(-1.6, -10), (1.8, 12), (-2.0, -12), (1.5, 10), (-1.3, -8)]
VIDEO_TILTS = [-1.5, 1.4, -1.3, 1.5, -1.4, 1.4, -1.2, 1.3]
GUIDE_TILTS = [-1.1, 1.1, -1.0, 1.0, -0.9]

NETWORK_LABELS = {
    "youtube": "YouTube",
    "tiktok": "TikTok",
    "instagram": "Instagram",
    "x": "X",
    "threads": "Threads",
    "linkedin": "LinkedIn",
}
NETWORK_QUALITY = {
    "youtube": "YOUTUBE",
    "tiktok": "TIKTOK",
    "instagram": "REELS",
    "x": "X VIDEO",
    "threads": "THREADS",
    "linkedin": "LINKEDIN",
}
MIME_BY_EXT = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


# ---------------------------------------------------------------------------------------------- formatting helpers

def fmt_duration(sec_val):
    if sec_val is None or sec_val == "":
        return ""
    try:
        sec = int(round(float(sec_val)))
    except (TypeError, ValueError):
        return ""
    if sec <= 0:
        return ""
    if sec >= 3600:
        h = sec // 3600
        m = (sec % 3600) // 60
        s = sec % 60
        return "%d:%02d:%02d" % (h, m, s)
    return "%02d:%02d" % (sec // 60, sec % 60)


def fmt_views(n):
    if n is None or n < 0:
        return ""
    if n >= 1_000_000:
        s = ("%.1f" % (n / 1_000_000.0)).rstrip("0").rstrip(".")
        return "%sM views" % s
    if n >= 1_000:
        s = ("%.1f" % (n / 1_000.0)).rstrip("0").rstrip(".")
        return "%sK views" % s
    return "%d views" % n


def split_brand(name, handle):
    raw = (name or handle or "CREATOR").strip().lstrip("@")
    words = [w for w in re.split(r"[\s._-]+", raw) if w]
    if len(words) >= 2:
        mid = max(1, len(words) // 2)
        return " ".join(words[:mid]).upper(), " ".join(words[mid:]).upper()
    return raw.upper(), "LINKS"


def first_line(caption, limit=86):
    if not caption:
        return ""
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in str(caption).splitlines()]
    lines = [ln for ln in lines if ln]
    if not lines:
        return ""
    text = lines[0]
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].strip()
    return (cut or text[: limit - 1]) + "…"


def rest_lines(caption, limit=240):
    if not caption:
        return ""
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in str(caption).splitlines()]
    lines = [ln for ln in lines if ln]
    if len(lines) <= 1:
        text = lines[0] if lines else ""
    else:
        text = " ".join(lines[1:])
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].strip()
    return (cut or text[: limit - 1]) + "…"


def profile_url_from_account(acc):
    u = (acc.get("url") or "").strip()
    if u.startswith("http"):
        return u
    net = (acc.get("network") or "").strip().lower()
    handle = (acc.get("handle") or "").strip().lstrip("@")
    if not handle:
        return ""
    if net == "youtube":
        return "https://www.youtube.com/@" + handle
    if net == "tiktok":
        return "https://www.tiktok.com/@" + handle
    if net == "instagram":
        return "https://www.instagram.com/%s/" % handle
    if net == "x":
        return "https://x.com/" + handle
    if net == "threads":
        return "https://www.threads.net/@" + handle
    if net == "linkedin":
        return "https://www.linkedin.com/in/" + handle
    return ""


def parse_int_or_none(val):
    if val is None or val == "":
        return None
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return None


def parse_float_or_none(val):
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def is_portrait_row(row, network):
    u = (row.get("url") or "").lower()
    if "/shorts/" in u:
        return True
    if network in ("tiktok", "instagram"):
        return True
    dur = parse_float_or_none(row.get("duration_s"))
    if dur is not None and 0 < dur <= 65 and network != "youtube":
        return True
    return False


# ---------------------------------------------------------------------------------------------- drafting from run

def draft_from_run(folder, run_dir, variant, theme, flt, max_videos, sort_mode):
    acc_path = os.path.join(run_dir, "account.json")
    posts_path = os.path.join(run_dir, "posts.csv")
    if not os.path.exists(acc_path) or not os.path.exists(posts_path):
        die("--from-run expects account.json and posts.csv in %s" % run_dir)

    acc = read_json(acc_path)
    _, rows = read_csv(posts_path)
    network = (acc.get("network") or "").strip().lower()
    handle = (acc.get("handle") or "").strip().lstrip("@")
    display_name = (acc.get("name") or "").strip() or (("@" + handle) if handle else "Creator")
    top_line, bottom_line = split_brand(acc.get("name"), handle)

    non_replies = [
        r for r in rows
        if not (r.get("reply_to") or "").strip() and not (r.get("reply_to_id") or "").strip()
    ]
    video_rows = [
        r for r in non_replies
        if ((r.get("type") or "").strip().lower() == "video"
            or (r.get("own_media") or "").strip().lower() == "video")
        and (r.get("url") or "").strip()
    ]
    candidates = video_rows or [r for r in non_replies if (r.get("url") or "").strip()]
    if not candidates:
        die("no posts with URLs found in %s" % run_dir)

    if sort_mode == "views":
        candidates.sort(
            key=lambda r: (parse_int_or_none(r.get("views")) or -1, r.get("published_at") or ""),
            reverse=True,
        )
    else:
        candidates.sort(
            key=lambda r: (r.get("published_at") or "", parse_int_or_none(r.get("views")) or -1),
            reverse=True,
        )

    def resolve_media_field(rel_val, fallback_url):
        rv = (rel_val or "").strip()
        if rv:
            abs_p = rv if os.path.isabs(rv) else os.path.join(run_dir, rv)
            if os.path.exists(abs_p):
                return os.path.relpath(abs_p, folder).replace(os.sep, "/")
        return (fallback_url or "").strip()

    def build_video_entry(r, idx, tag_prefix="EP"):
        cap = r.get("caption") or ""
        title = first_line(cap) or ("%s video %d" % (display_name, idx + 1))
        views_n = parse_int_or_none(r.get("views"))
        views_txt = fmt_views(views_n)
        pub = (r.get("published_at") or "")[:10]
        sub_parts = [x for x in (views_txt, pub) if x]
        dur = fmt_duration(r.get("duration_s"))
        url = (r.get("url") or "").strip()
        portrait = is_portrait_row(r, network)
        poster = resolve_media_field(r.get("cover_file"), r.get("cover_url"))
        video = resolve_media_field(r.get("video_file"), "")
        return {
            "id": "v%d" % (idx + 1),
            "tag": "SHORT" if portrait and "/shorts/" in url.lower() else ("%s %02d" % (tag_prefix, idx + 1)),
            "category": "shorts" if portrait else "videos",
            "format": "portrait" if portrait else "landscape",
            "duration": dur,
            "title": title,
            "sub": " · ".join(sub_parts) if sub_parts else (NETWORK_LABELS.get(network, "Video")),
            "poster": poster,
            "video": video,
            "url": url,
            "description": rest_lines(cap) or title,
            "views": views_n,
        }

    hero_row = candidates[0]
    hero_cap = hero_row.get("caption") or ""
    hero_title = first_line(hero_cap) or ("%s — Latest Video" % display_name)
    hero_views = fmt_views(parse_int_or_none(hero_row.get("views")))
    hero_dur = fmt_duration(hero_row.get("duration_s"))
    hero_url = (hero_row.get("url") or "").strip()
    hero_quality = "SHORTS" if "/shorts/" in hero_url.lower() else NETWORK_QUALITY.get(network, "VIDEO")
    hero = {
        "id": "hero",
        "kicker": "Top video" if sort_mode == "views" else "Latest video",
        "badge": "TOP" if sort_mode == "views" else "NEW",
        "title": hero_title,
        "sub": " · ".join(x for x in (display_name, hero_views) if x),
        "cta": "Watch now",
        "duration": hero_dur,
        "quality": hero_quality,
        "poster": resolve_media_field(hero_row.get("cover_file"), hero_row.get("cover_url")),
        "video": resolve_media_field(hero_row.get("video_file"), ""),
        "url": hero_url,
        "description": rest_lines(hero_cap) or hero_title,
    }

    strip_source = candidates[1 : 1 + max_videos] if len(candidates) > 1 else [candidates[0]]
    videos = [build_video_entry(r, i) for i, r in enumerate(strip_source)]

    has_shorts = any(v["format"] == "portrait" for v in videos)
    has_land = any(v["format"] == "landscape" for v in videos)
    filters = []
    if has_shorts and has_land:
        filters = [
            {"id": "all", "label": "All"},
            {"id": "videos", "label": "Videos"},
            {"id": "shorts", "label": "Shorts 9:16"},
        ]
    elif len(videos) >= 4:
        ranked = sorted(
            [v for v in videos if v.get("views") is not None],
            key=lambda v: v["views"],
            reverse=True,
        )
        if len(ranked) >= 4 and ranked[0]["views"] > ranked[-1]["views"]:
            top_ids = set(v["id"] for v in ranked[: max(2, len(ranked) // 2)])
            for v in videos:
                if v["id"] in top_ids:
                    v["categories"] = ["top"]
            filters = [
                {"id": "all", "label": "All"},
                {"id": "top", "label": "Top viewed"},
            ]

    for v in videos:
        v.pop("views", None)

    prof_url = profile_url_from_account(acc)
    net_label = NETWORK_LABELS.get(network, "Channel")
    pills = []
    compact_socials = []
    if prof_url:
        icon_name = network if network in ICON_STYLES else "globe"
        pills.append({
            "label": "Follow on %s" % net_label if network != "youtube" else "Subscribe on YouTube",
            "href": prof_url,
            "icon": icon_name,
            "primary": True,
        })
        compact_socials.append({
            "label": net_label,
            "href": prof_url,
            "icon": icon_name,
        })
    bio_link = (acc.get("link") or "").strip()
    if bio_link.startswith("http"):
        pills.append({
            "label": "Website & resources",
            "href": bio_link,
            "icon": "globe",
        })
        compact_socials.append({
            "label": "Website",
            "href": bio_link,
            "icon": "globe",
        })
    if not pills:
        pills.append({
            "label": "Watch latest video",
            "href": hero_url or "#",
            "icon": "play",
            "primary": True,
        })

    cfg = {
        "schema": SCHEMA,
        "config": {
            "variant": variant,
            "theme": theme,
            "float": flt,
        },
        "brand": {
            "topLine": top_line,
            "bottomLine": bottom_line,
            "tagline": (acc.get("bio") or "").strip().splitlines()[0][:110] if (acc.get("bio") or "").strip() else ("%s videos, links & highlights." % display_name),
            "footerLine": "Curated by %s" % display_name,
            "copyright": "%s · Links" % display_name,
            "partyTrack": "%s · Synth Groove" % display_name,
        },
        "compactSocials": compact_socials,
        "video": {
            "hero": hero,
            "stripHeading": "Latest videos" if sort_mode == "latest" else "Top videos",
            "filters": filters,
            "videos": videos,
            "pills": pills,
        },
    }

    if variant == "bonuses":
        cfg["bonuses"] = {
            "hero": hero,
            "items": [
                {
                    "id": "b1",
                    "badge": "FEATURED LINK",
                    "title": "%s — Resources & Links" % display_name,
                    "desc": "Edit this starter item in links.json with your download link or promo code.",
                    "href": bio_link if bio_link.startswith("http") else (prof_url or hero_url or "#"),
                    "icon": "gift",
                    "primary": True,
                }
            ],
            "clipsHeading": "Featured clips",
            "clips": videos[:4],
        }
    elif variant == "instructions":
        guide_items = []
        for idx, v in enumerate(videos[:5]):
            guide_items.append({
                "id": "g%d" % (idx + 1),
                "category": v.get("category") or "guides",
                "badge": v.get("tag") or "GUIDE",
                "readTime": "2 min read",
                "duration": v.get("duration") or "",
                "title": v["title"],
                "excerpt": v.get("description") or v.get("sub") or "",
                "poster": v.get("poster") or "",
                "video": v.get("video") or "",
                "url": v.get("url") or "",
                "primary": idx == 0,
                "icon": "sparkles",
                "full": {
                    "intro": v.get("description") or v["title"],
                    "points": [
                        {
                            "heading": "Key takeaway",
                            "body": "Watch the breakdown video above and edit these guide steps in links.json.",
                        }
                    ],
                    "cta": {"label": "Watch original post", "href": v.get("url") or prof_url or "#"},
                },
            })
        inst_hero = dict(hero)
        inst_hero["full"] = {
            "intro": hero.get("description") or hero["title"],
            "points": [
                {
                    "heading": "Overview",
                    "body": "Edit this guide's points, optional snippet, and tip inside links.json.",
                }
            ],
            "cta": {"label": "Watch original post", "href": hero_url or prof_url or "#"},
        }
        cfg["instructions"] = {
            "hero": inst_hero,
            "heading": "Guides & breakdowns",
            "filters": [{"id": "all", "label": "All"}] if guide_items else [],
            "items": guide_items,
        }

    return cfg


# ---------------------------------------------------------------------------------------------- validation

def _is_bad_url(val):
    s = str(val or "").strip().lower()
    if s.startswith("javascript:") or s.startswith("vbscript:"):
        return True
    if s.startswith("data:") and not s.startswith(("data:image/", "data:video/")):
        return True
    return False


def _scan_urls(obj, path, errors):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("href", "url", "embedUrl", "video", "poster") and isinstance(v, str) and v.strip():
                if _is_bad_url(v):
                    errors.append("FIX: %s.%s uses an unsafe URL scheme: %r" % (path, k, v[:60]))
                elif k in ("href", "url", "embedUrl") and v.strip().lower().startswith("data:"):
                    errors.append("FIX: %s.%s cannot use a data: URI" % (path, k))
            else:
                _scan_urls(v, "%s.%s" % (path, k), errors)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _scan_urls(v, "%s[%d]" % (path, i), errors)


def validate_config(cfg, variant, theme, flt):
    errors = []
    if not isinstance(cfg, dict):
        return ["FIX: links.json must contain a JSON object"]

    schema = cfg.get("schema")
    if schema is not None and schema != SCHEMA:
        errors.append("FIX: schema must be %r, got %r" % (SCHEMA, schema))

    if variant not in VARIANTS:
        errors.append("FIX: --variant must be one of %s, got %r" % (", ".join(VARIANTS), variant))

    custom_theme = cfg.get("customTheme")
    themes_map = cfg.get("themes")
    has_custom = isinstance(custom_theme, dict) and custom_theme.get("accent") and custom_theme.get("brand")
    has_theme_key = theme in THEMES or (isinstance(themes_map, dict) and theme in themes_map)
    if not has_theme_key and not has_custom:
        errors.append("FIX: --theme must be one of %s (or provide customTheme.accent + customTheme.brand)" % ", ".join(THEMES))

    if flt not in FLOATS:
        errors.append("FIX: --float must be one of %s, got %r" % (", ".join(FLOATS), flt))

    brand = cfg.get("brand")
    if not isinstance(brand, dict) or (not str(brand.get("topLine") or "").strip() and not str(brand.get("bottomLine") or "").strip()):
        errors.append("FIX: brand.topLine or brand.bottomLine is required")

    sec = cfg.get(variant) if variant in VARIANTS else None
    if not isinstance(sec, dict):
        errors.append("FIX: missing %r section in links.json for --variant %s" % (variant, variant))
        _scan_urls(cfg, "links", errors)
        return errors

    hero = sec.get("hero")
    if not isinstance(hero, dict) or not str(hero.get("title") or "").strip():
        errors.append("FIX: %s.hero.title is required" % variant)

    if variant == "video":
        vids = sec.get("videos") or []
        pills = sec.get("pills") or []
        if not vids and not pills:
            errors.append("FIX: video section needs at least 1 entry in videos or pills")
        for i, v in enumerate(vids):
            if not isinstance(v, dict) or not str(v.get("title") or "").strip():
                errors.append("FIX: video.videos[%d].title is required" % i)
        for i, p in enumerate(pills):
            if not isinstance(p, dict) or not str(p.get("label") or "").strip() or not str(p.get("href") or "").strip():
                errors.append("FIX: video.pills[%d] needs label and href" % i)
    elif variant == "bonuses":
        items = sec.get("items") or []
        if not items:
            errors.append("FIX: bonuses.items needs at least 1 entry")
        for i, b in enumerate(items):
            if not isinstance(b, dict) or not str(b.get("title") or "").strip():
                errors.append("FIX: bonuses.items[%d].title is required" % i)
            elif not str(b.get("href") or "").strip() and not str(b.get("code") or "").strip():
                errors.append("FIX: bonuses.items[%d] needs href or code" % i)
    elif variant == "instructions":
        items = sec.get("items") or []
        hero_full = isinstance(hero, dict) and isinstance(hero.get("full"), dict) and (hero["full"].get("intro") or hero["full"].get("points"))
        if not items and not hero_full:
            errors.append("FIX: instructions.items needs at least 1 guide (or instructions.hero.full)")
        for i, g in enumerate(items):
            if not isinstance(g, dict) or not str(g.get("title") or "").strip():
                errors.append("FIX: instructions.items[%d].title is required" % i)
            else:
                full = g.get("full") or {}
                if not str(full.get("intro") or "").strip() and not (full.get("points") or []) and not str(g.get("excerpt") or "").strip():
                    errors.append("FIX: instructions.items[%d] needs full.intro, full.points, or excerpt" % i)

    _scan_urls(cfg, "links", errors)
    return errors


# ---------------------------------------------------------------------------------------------- normalization & media

def _mime_for(path, data):
    ext = os.path.splitext(path)[1].lower()
    if ext in MIME_BY_EXT:
        return MIME_BY_EXT[ext]
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return "image/jpeg"


def _encode_image_data_uri(img_path, tmp_dir):
    with open(img_path, "rb") as f:
        raw = f.read()
    best_bytes = raw
    best_mime = _mime_for(img_path, raw)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg and len(raw) > 120_000 and not img_path.lower().endswith(".gif"):
        resized = os.path.join(tmp_dir, "thumb_%d.jpg" % abs(hash(img_path)))
        r = subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", img_path, "-vf", "scale='min(960,iw)':-2", "-q:v", "4", resized],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if r.returncode == 0 and os.path.exists(resized):
            with open(resized, "rb") as rf:
                cand = rf.read()
            if 0 < len(cand) < len(raw):
                best_bytes = cand
                best_mime = "image/jpeg"
    return "data:%s;base64,%s" % (best_mime, base64.b64encode(best_bytes).decode("ascii"))


def _resolve_poster(val, search_roots, inline_mode, tmp_dir, cache, warnings):
    s = str(val or "").strip()
    if not s or s.startswith("data:"):
        return s
    if s in cache:
        return cache[s]

    if re.match(r"^https?://", s, re.I):
        if inline_mode is True:
            stem = os.path.join(tmp_dir, "remote_%d" % len(cache))
            got, why = save_picture(s, stem, timeout=15)
            if got:
                uri = _encode_image_data_uri(got, tmp_dir)
                cache[s] = uri
                return uri
            warnings.append("note: could not inline remote poster %s (%s); keeping URL" % (s, why))
        cache[s] = s
        return s

    if inline_mode is False:
        cache[s] = s
        return s

    cand_path = s if os.path.isabs(s) else None
    if not cand_path:
        for root in search_roots:
            if not root:
                continue
            p = os.path.normpath(os.path.join(root, s))
            if os.path.isfile(p):
                cand_path = p
                break
    elif not os.path.isfile(cand_path):
        cand_path = None

    if cand_path:
        uri = _encode_image_data_uri(cand_path, tmp_dir)
        cache[s] = uri
        return uri

    cache[s] = s
    return s


def _apply_icon_style(obj, default_icon="play"):
    out = dict(obj)
    icon = (out.get("icon") or default_icon).strip()
    out["icon"] = icon
    st = ICON_STYLES.get(icon, DEFAULT_ICON_STYLE)
    for k in ("flood", "hoverInk", "glow", "chipBg", "chipInk", "iconColor", "accent"):
        if not out.get(k) and k in st:
            out[k] = st[k]
    return out


def prepare_data(cfg, variant, theme, flt, search_roots, inline_mode, tmp_dir, warnings, poster_cache=None):
    if poster_cache is None:
        poster_cache = {}
    local_videos = []

    def fix_media_item(item):
        out = dict(item)
        if out.get("poster"):
            out["poster"] = _resolve_poster(out["poster"], search_roots, inline_mode, tmp_dir, poster_cache, warnings)
        v = str(out.get("video") or "").strip()
        if v and not re.match(r"^(https?://|data:|blob:)", v, re.I):
            local_videos.append(v)
        return out

    themes_out = {k: dict(v) for k, v in THEME_PRESETS.items()}
    if isinstance(cfg.get("themes"), dict):
        for k, v in cfg["themes"].items():
            if isinstance(v, dict):
                themes_out[k] = dict(v)

    brand_in = cfg.get("brand") or {}
    brand_out = {
        "topLine": str(brand_in.get("topLine") or "").strip(),
        "bottomLine": str(brand_in.get("bottomLine") or "").strip(),
        "monogram": str(brand_in.get("monogram") or "").strip(),
        "tagline": str(brand_in.get("tagline") or "").strip(),
        "footerLine": str(brand_in.get("footerLine") or "").strip(),
        "copyright": str(brand_in.get("copyright") or "").strip(),
        "partyTrack": str(brand_in.get("partyTrack") or "Midnight Cut · Studio Synth").strip(),
    }
    if brand_in.get("pageTitle"):
        brand_out["pageTitle"] = str(brand_in["pageTitle"]).strip()
    if "showVibe" in brand_in:
        brand_out["showVibe"] = bool(brand_in["showVibe"])

    socials_out = []
    for s in cfg.get("compactSocials") or []:
        if not isinstance(s, dict) or not s.get("href"):
            continue
        so = _apply_icon_style(s, default_icon="globe")
        socials_out.append({
            "label": so.get("label") or so["icon"].title(),
            "href": so["href"],
            "icon": so["icon"],
            "chipBg": so["chipBg"],
            "chipInk": so["chipInk"],
        })

    data = {
        "config": {"variant": variant, "theme": theme, "float": flt},
        "brand": brand_out,
        "themes": themes_out,
        "compactSocials": socials_out,
    }
    if isinstance(cfg.get("customTheme"), dict):
        data["customTheme"] = dict(cfg["customTheme"])
    for extra in ("floatTags", "floatCaps"):
        if isinstance(cfg.get(extra), list) and cfg[extra]:
            data[extra] = list(cfg[extra])
    if isinstance(cfg.get("floatFrames"), list) and cfg["floatFrames"]:
        frames_out = []
        for fr in cfg["floatFrames"]:
            if isinstance(fr, dict) and fr.get("img"):
                frames_out.append({
                    "img": _resolve_poster(fr["img"], search_roots, inline_mode, tmp_dir, poster_cache, warnings),
                    "tc": fr.get("tc") or "",
                })
        if frames_out:
            data["floatFrames"] = frames_out

    sec = cfg[variant]
    if variant == "video":
        vids = []
        for i, v in enumerate(sec.get("videos") or []):
            vo = fix_media_item(v)
            vo.setdefault("id", "v%d" % (i + 1))
            if "tilt" not in vo:
                vo["tilt"] = VIDEO_TILTS[i % len(VIDEO_TILTS)]
            vids.append(vo)
        pills = []
        for i, p in enumerate(sec.get("pills") or []):
            po = _apply_icon_style(p, default_icon="link")
            r_def, x_def = PILL_TILTS[i % len(PILL_TILTS)]
            po.setdefault("r", r_def)
            po.setdefault("x", x_def)
            pills.append(po)
        data["video"] = {
            "hero": fix_media_item(sec["hero"]),
            "stripHeading": sec.get("stripHeading") or "Featured videos",
            "filters": list(sec.get("filters") or []),
            "videos": vids,
            "pills": pills,
        }
    elif variant == "bonuses":
        items = []
        for i, b in enumerate(sec.get("items") or []):
            bo = _apply_icon_style(b, default_icon="gift")
            bo.setdefault("id", "b%d" % (i + 1))
            r_def, x_def = BONUS_TILTS[i % len(BONUS_TILTS)]
            bo.setdefault("r", r_def)
            bo.setdefault("x", x_def)
            items.append(bo)
        clips = []
        for i, c in enumerate(sec.get("clips") or []):
            co = fix_media_item(c)
            co.setdefault("id", "bc%d" % (i + 1))
            if "tilt" not in co:
                co["tilt"] = VIDEO_TILTS[i % len(VIDEO_TILTS)]
            clips.append(co)
        data["bonuses"] = {
            "hero": fix_media_item(sec["hero"]),
            "items": items,
            "clipsHeading": sec.get("clipsHeading") or "See the bonuses in action",
            "clips": clips,
        }
    else:
        items = []
        for i, g in enumerate(sec.get("items") or []):
            go = _apply_icon_style(fix_media_item(g), default_icon="sparkles")
            go.setdefault("id", "g%d" % (i + 1))
            if "r" not in go:
                go["r"] = GUIDE_TILTS[i % len(GUIDE_TILTS)]
            items.append(go)
        hero = _apply_icon_style(fix_media_item(sec["hero"]), default_icon="sparkles")
        hero.setdefault("id", "g-hero")
        data["instructions"] = {
            "hero": hero,
            "heading": sec.get("heading") or "Instructions",
            "filters": list(sec.get("filters") or []),
            "items": items,
        }

    if local_videos:
        uniq = sorted(set(local_videos))
        warnings.append("note: local video file(s) referenced by relative path — keep them beside links.html when hosting: %s" % ", ".join(uniq))

    return data


def render_html(data, variant, theme, flt):
    for fn in ("page.html", "template.css", "template.js"):
        p = os.path.join(TEMPLATE_DIR, fn)
        if not os.path.exists(p):
            die("missing template file: %s" % p)

    with open(os.path.join(TEMPLATE_DIR, "page.html"), "r", encoding="utf-8") as f:
        page_tpl = f.read()
    with open(os.path.join(TEMPLATE_DIR, "template.css"), "r", encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(TEMPLATE_DIR, "template.js"), "r", encoding="utf-8") as f:
        js = f.read()

    brand = data.get("brand") or {}
    title = brand.get("pageTitle") or (("%s %s" % (brand.get("topLine", ""), brand.get("bottomLine", ""))).strip() + " · Links")
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    out = page_tpl
    out = out.replace(
        "<title>Motion Studio · Links</title>",
        "<title>%s</title>" % html.escape(title),
        1,
    )
    out = out.replace(
        '<body data-variant="video" data-theme="cyan" data-float="glass">',
        '<body data-variant="%s" data-theme="%s" data-float="%s">' % (html.escape(variant), html.escape(theme), html.escape(flt)),
        1,
    )
    out = out.replace(
        '<link rel="stylesheet" href="template.css">',
        "<style>\n%s\n</style>" % css,
        1,
    )
    script_re = re.compile(r'<script\s+src="data\.js"\s*></script>\s*<script\s+src="template\.js"\s*></script>')
    inline_scripts = "<script>\nwindow.LINKS_TEMPLATE_DATA = %s;\n%s\n</script>" % (data_json, js)
    if not script_re.search(out):
        die("template page.html missing expected data.js / template.js script tags")
    out = script_re.sub(lambda _: inline_scripts, out, count=1)
    return out


# ---------------------------------------------------------------------------------------------- CLI

def parse_args(argv):
    p = argparse.ArgumentParser(description="Build a standalone kinetic Creator Links Page HTML.")
    p.add_argument("folder", help="Run folder (holds links.json, or account.json + posts.csv)")
    p.add_argument("--variant", choices=VARIANTS, help="Template variant (video | bonuses | instructions)")
    p.add_argument("--theme", help="Glow theme (cyan | mint | ember, or custom theme key)")
    p.add_argument("--float", dest="flt", choices=FLOATS, help="Floating elements style (glass | tags | keys | frames | caps)")
    p.add_argument("--config", default="links.json", help="Config file path inside folder or absolute path")
    p.add_argument("--from-run", help="Account run folder (account.json + posts.csv) to draft links.json from")
    p.add_argument("--refresh-from-run", action="store_true", help="Overwrite links.json when --from-run is given")
    p.add_argument("--max-videos", type=int, default=8, help="Max video cards in the horizontal strip (default 8)")
    p.add_argument("--sort", choices=("latest", "views"), default="latest", help="Sort order when drafting from posts.csv")
    grp = p.add_mutually_exclusive_group()
    grp.add_argument("--inline-posters", action="store_true", help="Download and inline remote poster URLs as data URIs too")
    grp.add_argument("--no-inline-posters", action="store_true", help="Do not inline any local or remote posters")
    p.add_argument("--out", help="Output HTML file path (or output directory with --all-themes)")
    p.add_argument("--all-themes", action="store_true", help="Build all 3 glow themes (cyan, mint, ember)")
    p.add_argument("--check", action="store_true", help="Validate config only; write no HTML")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    folder = os.path.abspath(args.folder)
    os.makedirs(folder, exist_ok=True)

    cfg_path = args.config if os.path.isabs(args.config) else os.path.join(folder, args.config)
    run_dir = os.path.abspath(args.from_run) if args.from_run else None
    if not run_dir and not os.path.exists(cfg_path):
        if os.path.exists(os.path.join(folder, "account.json")) and os.path.exists(os.path.join(folder, "posts.csv")):
            run_dir = folder

    drafted = False
    if run_dir and (args.refresh_from_run or not os.path.exists(cfg_path)):
        variant0 = args.variant or "video"
        theme0 = args.theme or "cyan"
        flt0 = args.flt or "glass"
        cfg = draft_from_run(folder, run_dir, variant0, theme0, flt0, max(1, args.max_videos), args.sort)
        write_json(cfg_path, cfg)
        drafted = True
    elif os.path.exists(cfg_path):
        cfg = read_json(cfg_path)
        if run_dir and args.from_run:
            sys.stderr.write("note: using existing %s (pass --refresh-from-run to regenerate from %s)\n" % (cfg_path, run_dir))
    else:
        die("no %s found in %s (create links.json or pass --from-run <account run>)" % (args.config, folder))

    cdef = cfg.get("config") or {}
    variant = args.variant or cdef.get("variant") or "video"
    theme = args.theme or cdef.get("theme") or "cyan"
    flt = args.flt or cdef.get("float") or "glass"

    errors = validate_config(cfg, variant, theme, flt)
    if errors:
        for e in errors:
            sys.stderr.write(e + "\n")
        return 1

    if args.check:
        if drafted:
            print("drafted %s" % cfg_path)
        print("OK: %s (variant=%s theme=%s float=%s)" % (cfg_path, variant, theme, flt))
        return 0

    inline_mode = True if args.inline_posters else (False if args.no_inline_posters else None)
    search_roots = [folder]
    if run_dir and run_dir != folder:
        search_roots.append(run_dir)
    if os.path.dirname(cfg_path) not in search_roots:
        search_roots.append(os.path.dirname(cfg_path))

    warnings = []
    poster_cache = {}
    with tempfile.TemporaryDirectory(prefix="rea-links-") as tmp_dir:
        themes_to_build = list(THEMES) if args.all_themes else [theme]
        written = []
        for t in themes_to_build:
            data = prepare_data(cfg, variant, t, flt, search_roots, inline_mode, tmp_dir, warnings, poster_cache)
            page_html = render_html(data, variant, t, flt)
            if args.all_themes:
                if args.out:
                    out_arg = args.out if os.path.isabs(args.out) else os.path.join(folder, args.out)
                    if out_arg.endswith(".html"):
                        stem, ext = os.path.splitext(out_arg)
                        out_path = "%s-%s%s" % (stem, t, ext)
                    else:
                        out_path = os.path.join(out_arg, "links-%s.html" % t)
                else:
                    out_path = os.path.join(folder, "links-variants", "links-%s.html" % t)
            else:
                if args.out:
                    out_path = args.out if os.path.isabs(args.out) else os.path.join(folder, args.out)
                else:
                    out_path = os.path.join(folder, "links.html")
            write_text(out_path, page_html)
            written.append((t, out_path, len(page_html.encode("utf-8"))))

    for w in sorted(set(warnings)):
        sys.stderr.write(w + "\n")
    if drafted:
        print("drafted %s" % cfg_path)
    sec = cfg[variant]
    if variant == "video":
        counts = "%d videos, %d pills" % (len(sec.get("videos") or []), len(sec.get("pills") or []))
    elif variant == "bonuses":
        counts = "%d bonus cards, %d clips" % (len(sec.get("items") or []), len(sec.get("clips") or []))
    else:
        counts = "%d guides" % len(sec.get("items") or [])

    for t, out_path, nbytes in written:
        print("wrote %s (%s / %s / %s · %s · %.1f KB)" % (out_path, variant, t, flt, counts, nbytes / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
