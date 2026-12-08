#!/usr/bin/env python3
"""Tests for the Creator Links Page builder (links_page.py) and templates/links/.

    python3 tests/rea-viral/test_links_page.py [--work DIR]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
CAND_MOODBOARD = os.path.dirname(os.path.dirname(HERE))
CAND_PUB = os.path.dirname(HERE)
if os.path.isdir(os.path.join(CAND_MOODBOARD, "rea-viral", "skill", "scripts")):
    REPO = CAND_MOODBOARD
    SK = os.path.join(REPO, "rea-viral", "skill", "scripts")
    TPL = os.path.join(REPO, "rea-viral", "skill", "templates", "links")
else:
    REPO = CAND_PUB
    SK = os.path.join(REPO, "skill", "scripts")
    TPL = os.path.join(REPO, "skill", "templates", "links")

LINKS_PAGE = os.path.join(SK, "links_page.py")
FIXTURE_MAIN = os.path.join(HERE, "fixtures", "main")
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

WORK_ROOT = None


def run_links(args):
    return subprocess.run([sys.executable, "-I", LINKS_PAGE] + args, capture_output=True, text=True, env=ENV)


def write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_data(html_text):
    m = re.search(r"window\.LINKS_TEMPLATE_DATA\s*=\s*(\{.*?\});\s*\n", html_text, re.S)
    if not m:
        raise AssertionError("window.LINKS_TEMPLATE_DATA not found in HTML")
    raw = m.group(1).replace("<\\/", "</")
    return json.loads(raw)


def sample_full_config():
    return {
        "schema": "rea-viral/links@1",
        "config": {"variant": "video", "theme": "cyan", "float": "glass"},
        "brand": {
            "topLine": "CREATOR",
            "bottomLine": "STUDIO",
            "tagline": "3D motion breakdowns, perks, and step-by-step recipes.",
            "footerLine": "Curated by Creator Studio",
            "copyright": "© 2026 Creator Studio",
            "partyTrack": "Neon Cut · Synth",
        },
        "compactSocials": [
            {"label": "YouTube", "href": "https://www.youtube.com/@creatorstudio", "icon": "youtube"},
            {"label": "X", "href": "https://x.com/creatorstudio", "icon": "x"},
        ],
        "video": {
            "hero": {
                "kicker": "Latest video",
                "badge": "NEW",
                "title": "3D Camera Rigging </script><script>alert(1)</script> Breakdown",
                "sub": "@creatorstudio · 48K views",
                "cta": "Watch now",
                "duration": "08:42",
                "quality": "4K",
                "poster": "covers/hero.jpg",
                "url": "https://www.youtube.com/watch?v=BkNQLADL7EA",
                "description": "Full walkthrough with camera rig tips.",
            },
            "filters": [
                {"id": "all", "label": "All"},
                {"id": "videos", "label": "Videos"},
                {"id": "shorts", "label": "Shorts 9:16"},
            ],
            "videos": [
                {
                    "tag": "EP 12",
                    "category": "videos",
                    "format": "landscape",
                    "duration": "05:30",
                    "title": "Vimeo Lighting Reel",
                    "sub": "19K views",
                    "poster": "covers/v1.webp",
                    "url": "https://vimeo.com/132038125",
                },
                {
                    "tag": "SHORT 01",
                    "category": "shorts",
                    "format": "portrait",
                    "duration": "00:44",
                    "title": "YouTube Shorts Hook",
                    "sub": "9:16 · 120K views",
                    "poster": "covers/v2.webp",
                    "url": "https://www.youtube.com/shorts/vL85v69PUAI",
                },
                {
                    "tag": "REEL 02",
                    "category": "shorts",
                    "format": "portrait",
                    "duration": "00:38",
                    "title": "TikTok Cut Breakdown",
                    "sub": "9:16 · 84K views",
                    "poster": "covers/v1.webp",
                    "url": "https://www.tiktok.com/@lvcifer101/video/7590202887263833366",
                },
                {
                    "tag": "IG 03",
                    "category": "shorts",
                    "format": "portrait",
                    "duration": "00:29",
                    "title": "Instagram Reel Loop",
                    "sub": "9:16 · 62K views",
                    "poster": "covers/v2.webp",
                    "url": "https://www.instagram.com/socialmon.ai/reel/DUHL2gJj7is/",
                },
            ],
            "pills": [
                {"label": "Subscribe on YouTube", "href": "https://youtube.com/@creatorstudio", "icon": "youtube", "primary": True},
                {"label": "Follow on X", "href": "https://x.com/creatorstudio", "icon": "x"},
                {"label": "Connect on LinkedIn", "href": "https://linkedin.com/in/creatorstudio", "icon": "linkedin"},
            ],
        },
        "bonuses": {
            "hero": {
                "kicker": "Bonus walkthrough",
                "badge": "2 PERKS",
                "title": "Free LUT Pack & Studio Discount",
                "sub": "2 min tour",
                "cta": "Play tour",
                "duration": "02:18",
                "poster": "covers/hero.jpg",
                "url": "https://www.youtube.com/watch?v=BkNQLADL7EA",
            },
            "items": [
                {
                    "badge": "FREE PACK",
                    "timestamp": "00:24",
                    "seekSec": 24,
                    "title": "Cinema LUTs + Rig",
                    "desc": "Direct download ZIP",
                    "href": "https://example.com/kit",
                    "icon": "gift",
                    "primary": True,
                },
                {
                    "badge": "33% OFF",
                    "timestamp": "00:58",
                    "seekSec": 58,
                    "title": "Studio Pro Deal",
                    "desc": "Copy code below",
                    "code": "CREATOR33",
                    "href": "https://example.com/deal",
                    "icon": "tag",
                },
            ],
            "clipsHeading": "See the bonuses in action",
            "clips": [
                {
                    "tag": "CLIP 01",
                    "duration": "00:36",
                    "title": "Before / After LUTs",
                    "sub": "6 film looks",
                    "poster": "covers/v1.webp",
                    "url": "https://www.youtube.com/shorts/vL85v69PUAI",
                }
            ],
        },
        "instructions": {
            "hero": {
                "badge": "GUIDE 01",
                "kicker": "Spotlight",
                "title": "3D Rim-Light Recipe",
                "sub": "3 min read",
                "cta": "Read full guide",
                "duration": "04:10",
                "poster": "covers/hero.jpg",
                "url": "https://www.youtube.com/watch?v=BkNQLADL7EA",
                "full": {
                    "intro": "Clean rim separation in 3 steps.",
                    "points": [{"heading": "1. Rim light", "body": "Place edge light at 135 deg."}],
                    "snippet": {"label": "FFmpeg", "code": "ffmpeg -i in.mov -c:v libx264 out.mp4"},
                    "tip": "Keep hero videos under 500 KB.",
                    "cta": {"label": "Download scene", "href": "https://example.com/scene"},
                },
            },
            "heading": "Instructions",
            "filters": [{"id": "all", "label": "All"}, {"id": "3d", "label": "3D"}],
            "items": [
                {
                    "category": "3d",
                    "badge": "LIGHTING",
                    "readTime": "4 min read",
                    "duration": "05:00",
                    "title": "Macro Subsurface Setup",
                    "excerpt": "Three-light studio rig.",
                    "poster": "covers/v2.webp",
                    "url": "https://vimeo.com/132038125",
                    "primary": True,
                    "icon": "sparkles",
                    "full": {
                        "intro": "Backlight thin organic surfaces.",
                        "points": [{"heading": "Backlight", "body": "2.5x key behind subject."}],
                        "snippet": {"label": "Ratio", "code": "Back: 100% | Rim: 45%"},
                        "tip": "Use negative fill in front.",
                        "cta": {"label": "Open docs", "href": "https://example.com/docs"},
                    },
                }
            ],
        },
    }


class LinksPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if WORK_ROOT:
            cls.work = os.path.abspath(WORK_ROOT)
            os.makedirs(cls.work, exist_ok=True)
            cls._cleanup = False
        else:
            cls.work = tempfile.mkdtemp(prefix="rea-links-py-")
            cls._cleanup = True

    @classmethod
    def tearDownClass(cls):
        if cls._cleanup and os.path.isdir(cls.work):
            shutil.rmtree(cls.work, ignore_errors=True)

    def test_from_run_drafts_and_builds(self):
        d = os.path.join(self.work, "from_run")
        r = run_links([d, "--from-run", FIXTURE_MAIN, "--max-videos", "6"])
        self.assertEqual(r.returncode, 0, r.stderr)
        cfg_path = os.path.join(d, "links.json")
        html_path = os.path.join(d, "links.html")
        self.assertTrue(os.path.exists(cfg_path))
        self.assertTrue(os.path.exists(html_path))

        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertEqual(cfg["schema"], "rea-viral/links@1")
        self.assertEqual(cfg["brand"]["topLine"], "FIXTURE")
        self.assertEqual(cfg["brand"]["bottomLine"], "MAIN")
        self.assertEqual(len(cfg["video"]["videos"]), 6)
        self.assertTrue(len(cfg["video"]["pills"]) >= 1)

        page = read_text(html_path)
        self.assertIn('<body data-variant="video" data-theme="cyan" data-float="glass">', page)
        self.assertNotIn('<link rel="stylesheet" href="template.css">', page)
        self.assertNotIn('<script src="data.js">', page)
        self.assertNotIn('<script src="template.js">', page)
        self.assertIn("window.LINKS_TEMPLATE_DATA =", page)

        d_views = os.path.join(self.work, "from_run_views")
        rv = run_links([d_views, "--from-run", FIXTURE_MAIN, "--sort", "views", "--max-videos", "4"])
        self.assertEqual(rv.returncode, 0, rv.stderr)
        with open(os.path.join(d_views, "links.json"), encoding="utf-8") as f:
            cfg_v = json.load(f)
        self.assertEqual(cfg_v["video"]["hero"]["badge"], "TOP")

    def test_all_variants_themes_floats_and_script_escape(self):
        d = os.path.join(self.work, "matrix")
        covers = os.path.join(d, "covers")
        os.makedirs(covers, exist_ok=True)
        shutil.copyfile(os.path.join(TPL, "media", "film-front.jpg"), os.path.join(covers, "hero.jpg"))
        shutil.copyfile(os.path.join(TPL, "media", "colibri.webp"), os.path.join(covers, "v1.webp"))
        shutil.copyfile(os.path.join(TPL, "media", "botanica.webp"), os.path.join(covers, "v2.webp"))
        write_json(os.path.join(d, "links.json"), sample_full_config())

        for variant in ("video", "bonuses", "instructions"):
            for theme in ("cyan", "mint", "ember"):
                for flt in ("glass", "tags", "keys", "frames", "caps"):
                    out_p = os.path.join(d, "out", "%s-%s-%s.html" % (variant, theme, flt))
                    r = run_links([d, "--variant", variant, "--theme", theme, "--float", flt, "--out", out_p])
                    self.assertEqual(r.returncode, 0, "%s/%s/%s failed: %s" % (variant, theme, flt, r.stderr))
                    html_txt = read_text(out_p)
                    self.assertIn('<body data-variant="%s" data-theme="%s" data-float="%s">' % (variant, theme, flt), html_txt)
                    # Script tag breakout check: only one </script> closing tag at the end of the page
                    self.assertEqual(html_txt.count("</script>"), 1)
                    data = extract_data(html_txt)
                    self.assertEqual(data["config"], {"variant": variant, "theme": theme, "float": flt})
                    if variant == "video":
                        self.assertTrue(data["video"]["hero"]["poster"].startswith("data:image/"))
                    elif variant == "bonuses":
                        self.assertTrue(data["bonuses"]["hero"]["poster"].startswith("data:image/"))
                    else:
                        self.assertTrue(data["instructions"]["hero"]["poster"].startswith("data:image/"))

    def test_all_themes_flag(self):
        d = os.path.join(self.work, "allthemes")
        os.makedirs(os.path.join(d, "covers"), exist_ok=True)
        shutil.copyfile(os.path.join(TPL, "media", "film-front.jpg"), os.path.join(d, "covers", "hero.jpg"))
        shutil.copyfile(os.path.join(TPL, "media", "colibri.webp"), os.path.join(d, "covers", "v1.webp"))
        shutil.copyfile(os.path.join(TPL, "media", "botanica.webp"), os.path.join(d, "covers", "v2.webp"))
        write_json(os.path.join(d, "links.json"), sample_full_config())

        r = run_links([d, "--variant", "bonuses", "--float", "caps", "--all-themes"])
        self.assertEqual(r.returncode, 0, r.stderr)
        for t in ("cyan", "mint", "ember"):
            p = os.path.join(d, "links-variants", "links-%s.html" % t)
            self.assertTrue(os.path.exists(p), "missing " + p)
            self.assertIn('data-theme="%s"' % t, read_text(p))

    def test_minimal_autofill_custom_theme_and_no_inline(self):
        d = os.path.join(self.work, "minimal")
        os.makedirs(os.path.join(d, "covers"), exist_ok=True)
        shutil.copyfile(os.path.join(TPL, "media", "film-front.jpg"), os.path.join(d, "covers", "hero.jpg"))
        cfg = {
            "schema": "rea-viral/links@1",
            "config": {"variant": "video", "theme": "cyan", "float": "tags"},
            "customTheme": {"accent": "#FF00FF", "brand": "#7C3AED", "chipPalette": ["#FF00FF", "#7C3AED", "#FAFAF8"]},
            "brand": {"topLine": "MINIMAL", "bottomLine": "TEST"},
            "video": {
                "hero": {"title": "Hero", "poster": "covers/hero.jpg", "url": "https://youtu.be/BkNQLADL7EA"},
                "videos": [{"title": "Short 1", "poster": "covers/hero.jpg", "url": "https://www.youtube.com/shorts/vL85v69PUAI"}],
                "pills": [{"label": "YouTube", "href": "https://youtube.com", "icon": "youtube"}],
            },
        }
        write_json(os.path.join(d, "links.json"), cfg)

        r = run_links([d, "--no-inline-posters"])
        self.assertEqual(r.returncode, 0, r.stderr)
        data = extract_data(read_text(os.path.join(d, "links.html")))
        pill = data["video"]["pills"][0]
        self.assertTrue(pill["flood"].startswith("linear-gradient"))
        self.assertEqual(pill["chipBg"], "#FF0000")
        self.assertIn("r", pill)
        self.assertIn("x", pill)
        self.assertIn("tilt", data["video"]["videos"][0])
        self.assertEqual(data["customTheme"]["accent"], "#FF00FF")
        self.assertEqual(data["video"]["hero"]["poster"], "covers/hero.jpg")

    def test_validation_failures(self):
        bad_cases = [
            ("bad_schema", {"schema": "wrong/1", "brand": {"topLine": "A"}, "video": {"hero": {"title": "H"}, "pills": [{"label": "L", "href": "https://x.com"}]}}, []),
            ("missing_brand", {"schema": "rea-viral/links@1", "brand": {}, "video": {"hero": {"title": "H"}, "pills": [{"label": "L", "href": "https://x.com"}]}}, []),
            ("missing_hero", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "video": {"hero": {}, "pills": [{"label": "L", "href": "https://x.com"}]}}, []),
            ("empty_video", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "video": {"hero": {"title": "H"}, "videos": [], "pills": []}}, []),
            ("bad_theme", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "video": {"hero": {"title": "H"}, "pills": [{"label": "L", "href": "https://x.com"}]}}, ["--theme", "neon"]),
            ("bad_bonus", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "bonuses": {"hero": {"title": "H"}, "items": [{"title": "No link or code"}]}}, ["--variant", "bonuses"]),
            ("bad_guide", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "instructions": {"hero": {"title": "H"}, "items": [{"title": "Empty guide"}]}}, ["--variant", "instructions"]),
            ("xss_href", {"schema": "rea-viral/links@1", "brand": {"topLine": "A"}, "video": {"hero": {"title": "H"}, "pills": [{"label": "Bad", "href": "javascript:alert(1)"}]}}, []),
        ]
        for name, cfg, extra_args in bad_cases:
            d = os.path.join(self.work, "bad_" + name)
            write_json(os.path.join(d, "links.json"), cfg)
            r = run_links([d, "--check"] + extra_args)
            self.assertNotEqual(r.returncode, 0, "expected failure for " + name)
            self.assertIn("FIX:", r.stderr, "expected FIX line for " + name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--work", help="Working directory for test outputs")
    known, rest = p.parse_known_args()
    WORK_ROOT = known.work
    unittest.main(argv=[sys.argv[0]] + rest, verbosity=2)
