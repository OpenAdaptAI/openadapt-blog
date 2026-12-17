"""Tests for scripts/validate_head_assets.py and the assets it checks.

A link shared on X, LinkedIn or Slack shows the page's og:image. The blog
set no image, so every shared link showed a text-only card. Every page also
linked a Safari pinned-tab icon that the blog never shipped, which returned
404. These tests check that every rendered page names a preview image, and
links only icons, that the site ships.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import struct
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "validate_head_assets.py"
SPEC = importlib.util.spec_from_file_location("validate_head_assets", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
head = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(head)

IMAGE = "https://blog.openadapt.ai/og-default.png"
X_HOSTS = {"x.com", "www.x.com", "twitter.com", "www.twitter.com"}


class AnchorParser(HTMLParser):
    """Collect links, labels and study evidence from the minified site."""

    def __init__(self) -> None:
        super().__init__()
        self.anchors: list[dict[str, str]] = []
        self.nav_links: dict[str, set[str]] = {}
        self.nav = ""
        self.theme = None
        self.archive_tags: list[str] = []
        self.gauges: list[float] = []
        self.parts: list[str] = []
        self.classes: set[str] = set()
        self.in_main = False
        self.article_body = ""

    def handle_data(self, data: str) -> None:
        if self.in_main:
            self.parts.append(data)
        elif '"articleBody"' in data:
            self.article_body = " ".join(json.loads(data)["articleBody"].split())

    @property
    def text(self) -> str:
        return " ".join(" ".join(self.parts).split())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key: value or "" for key, value in attrs}
        self.classes.update(attributes.get("class", "").split())
        if tag == "main":
            self.in_main = True
        elif tag == "html":
            self.theme = attributes.get("data-theme")
        elif tag == "nav":
            self.nav = attributes.get("aria-label", "")
        elif tag == "article" and "oa-index-row" in attributes.get("class", "").split():
            self.archive_tags.append(attributes.get("data-tags", ""))
        elif tag == "rect" and attributes.get("class") == "hab-false-bar":
            self.gauges.append(float(attributes["width"]))
        elif tag == "a":
            self.anchors.append(attributes)
            if self.nav:
                self.nav_links.setdefault(self.nav, set()).add(attributes.get("href", ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "main":
            self.in_main = False
        elif tag == "nav":
            self.nav = ""


def page(*tags: str) -> str:
    return "<!doctype html><html><head>" + "".join(tags) + "</head><body><main></main></body></html>"


def preview_tags(image: str = IMAGE, card: str = "summary_large_image") -> list[str]:
    return [
        '<meta property="og:url" content="https://blog.openadapt.ai/">',
        f'<meta property="og:image" content="{image}">',
        f'<meta name="twitter:card" content="{card}">',
        f'<meta name="twitter:image" content="{image}">',
    ]


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise AssertionError(f"{path} is not a PNG file")
    return struct.unpack(">II", data[16:24])


class PreviewImageCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # Nest the build one level down, so a test can put a file just outside
        # it without writing to the shared system temp directory.
        self.public = Path(directory.name) / "public"
        self.public.mkdir()
        (self.public / "og-default.png").write_bytes(b"png")

    def check(self, html: str) -> list[str]:
        return head.check_page(html, "index.html", self.public)

    def test_page_with_a_shipped_preview_image_passes(self) -> None:
        self.assertEqual([], self.check(page(*preview_tags())))

    def test_page_without_og_image_fails(self) -> None:
        tags = [t for t in preview_tags() if "og:image" not in t]
        problems = self.check(page(*tags))
        self.assertTrue(any("og:image" in p for p in problems), problems)

    def test_page_without_twitter_image_fails(self) -> None:
        tags = [t for t in preview_tags() if "twitter:image" not in t]
        problems = self.check(page(*tags))
        self.assertTrue(any("twitter:image" in p for p in problems), problems)

    def test_text_only_twitter_card_fails(self) -> None:
        problems = self.check(page(*preview_tags(card="summary")))
        self.assertTrue(any("summary_large_image" in p for p in problems), problems)

    def test_the_head_the_blog_shipped_fails(self) -> None:
        # The head on blog.openadapt.ai on 2026-10-09: no image at all.
        shipped = page(
            '<meta property="og:url" content="https://blog.openadapt.ai/">',
            '<meta property="og:title" content="OpenAdapt Blog">',
            '<meta name="twitter:card" content="summary">',
        )
        problems = self.check(shipped)
        self.assertEqual(3, len(problems), problems)

    def test_image_missing_from_the_build_fails(self) -> None:
        missing = "https://blog.openadapt.ai/missing.png"
        problems = self.check(page(*preview_tags(image=missing)))
        self.assertTrue(any("no file" in p and "missing.png" in p for p in problems), problems)

    def test_relative_or_offsite_image_fails(self) -> None:
        # Link-preview crawlers need an absolute URL, and an image on another
        # host can move without this build noticing.
        for image in ("/og-default.png", "http://blog.openadapt.ai/og-default.png",
                      "https://example.com/og-default.png"):
            problems = self.check(page(*preview_tags(image=image)))
            self.assertTrue(any("absolute https://blog.openadapt.ai/" in p for p in problems),
                            (image, problems))

    def test_two_preview_images_fail(self) -> None:
        tags = preview_tags() + [f'<meta property="og:image" content="{IMAGE}">']
        problems = self.check(page(*tags))
        self.assertTrue(any("exactly one og:image" in p for p in problems), problems)

    def test_path_outside_the_build_is_not_accepted(self) -> None:
        # The file exists one level above the build, so only the path
        # traversal guard in local_file() can reject it.
        outside = "https://blog.openadapt.ai/../og-default.png"
        (self.public.parent / "og-default.png").write_bytes(b"png")
        problems = self.check(page(*preview_tags(image=outside)))
        self.assertEqual(2, len(problems), problems)
        for key, problem in zip(("og:image", "twitter:image"), problems):
            self.assertIn(key, problem)
            self.assertIn("has no file in the build", problem)

    def test_redirect_page_is_skipped(self) -> None:
        alias = page('<meta http-equiv=refresh content="0; url=https://blog.openadapt.ai/">')
        self.assertTrue(head.is_redirect(alias))
        self.assertEqual([], self.check(alias))


class IconLinkCheckTests(unittest.TestCase):
    """PaperMod links a Safari pinned-tab icon that the blog never shipped."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.public = Path(directory.name)
        for name in ("og-default.png", "favicon.ico", "safari-pinned-tab.svg"):
            (self.public / name).write_bytes(b"x")

    def check(self, *links: str, label: str = "index.html") -> list[str]:
        return head.check_page(page(*preview_tags(), *links), label, self.public)

    def test_icons_the_build_ships_pass(self) -> None:
        links = (
            '<link rel="icon" href="https://blog.openadapt.ai/favicon.ico">',
            '<link rel="mask-icon" href="https://blog.openadapt.ai/safari-pinned-tab.svg">',
        )
        self.assertEqual([], self.check(*links))

    def test_the_missing_pinned_tab_icon_fails(self) -> None:
        # Every page on blog.openadapt.ai linked this file on 2026-10-09, and
        # it returned 404.
        (self.public / "safari-pinned-tab.svg").unlink()
        problems = self.check('<link rel=mask-icon href=https://blog.openadapt.ai/safari-pinned-tab.svg>')
        self.assertEqual(1, len(problems), problems)
        self.assertIn("mask-icon", problems[0])
        self.assertIn("safari-pinned-tab.svg", problems[0])

    def test_every_icon_kind_is_checked(self) -> None:
        for rel in ("icon", "shortcut icon", "apple-touch-icon", "mask-icon", "manifest"):
            problems = self.check(f'<link rel="{rel}" href="https://blog.openadapt.ai/gone.png">')
            self.assertTrue(any("gone.png" in p for p in problems), (rel, problems))

    def test_relative_href_resolves_against_the_page(self) -> None:
        (self.public / "posts" / "a").mkdir(parents=True)
        (self.public / "posts" / "a" / "icon.png").write_bytes(b"x")
        label = "posts/a/index.html"
        self.assertEqual([], self.check('<link rel="icon" href="icon.png">', label=label))
        self.assertEqual([], self.check('<link rel="icon" href="/favicon.ico">', label=label))
        problems = self.check('<link rel="icon" href="/posts/a/gone.png">', label=label)
        self.assertTrue(any("gone.png" in p for p in problems), problems)

    def test_other_links_and_other_hosts_are_not_checked(self) -> None:
        links = (
            '<link rel="canonical" href="https://blog.openadapt.ai/missing/">',
            '<link rel="stylesheet" href="https://blog.openadapt.ai/missing.css">',
            '<link rel="icon" href="https://openadapt.ai/favicon.ico">',
        )
        self.assertEqual([], self.check(*links))


@unittest.skipIf(tomllib is None, "reading hugo.toml needs Python 3.11+")
class IconSourceTests(unittest.TestCase):
    def test_every_icon_the_theme_links_ships(self) -> None:
        # PaperMod writes a link for each of these keys and falls back to a
        # default file name when one is unset, so each must be set and shipped.
        config = tomllib.loads((ROOT / "hugo.toml").read_text(encoding="utf-8"))
        assets = config.get("params", {}).get("assets", {})
        problems = []
        for key in ("favicon", "favicon16x16", "favicon32x32", "apple_touch_icon", "safari_pinned_tab"):
            value = assets.get(key)
            if not value:
                problems.append(f"set params.assets.{key} in hugo.toml")
            elif not (ROOT / "static" / value.lstrip("/")).is_file():
                problems.append(f"params.assets.{key} = {value!r} has no file in static/")
        self.assertEqual([], problems)

    def test_pinned_tab_icon_is_an_svg(self) -> None:
        path = ROOT / "static" / "safari-pinned-tab.svg"
        self.assertTrue(path.is_file(), "static/safari-pinned-tab.svg is missing")
        root = ElementTree.parse(path).getroot()
        self.assertEqual("{http://www.w3.org/2000/svg}svg", root.tag)


@unittest.skipIf(tomllib is None, "reading hugo.toml needs Python 3.11+")
class SocialIconSourceTests(unittest.TestCase):
    """PaperMod draws the retired Twitter bird for a social icon named "twitter"."""

    def test_the_x_account_uses_the_x_icon(self) -> None:
        config = tomllib.loads((ROOT / "hugo.toml").read_text(encoding="utf-8"))
        icons = config.get("params", {}).get("socialIcons", [])
        x_links = [i for i in icons if urlparse(i.get("url", "")).netloc.lower() in X_HOSTS]
        self.assertTrue(x_links, "hugo.toml has no social icon for the X account")
        self.assertEqual(["x"] * len(x_links), [i.get("name") for i in x_links])
        self.assertNotIn("twitter", [i.get("name") for i in icons])


@unittest.skipIf(tomllib is None, "reading hugo.toml needs Python 3.11+")
class PreviewImageSourceTests(unittest.TestCase):
    def test_site_default_image_ships_at_the_preview_size(self) -> None:
        config = tomllib.loads((ROOT / "hugo.toml").read_text(encoding="utf-8"))
        images = config.get("params", {}).get("images", [])
        self.assertTrue(images, "set params.images in hugo.toml to the default preview image")
        path = ROOT / "static" / images[0].lstrip("/")
        self.assertTrue(path.is_file(), f"{path.relative_to(ROOT)} is missing")
        # The size X and LinkedIn crop large link previews to.
        self.assertEqual((1200, 630), png_size(path))


@unittest.skipUnless(
    shutil.which("hugo") and (ROOT / "themes" / "PaperMod" / "theme.toml").is_file(),
    "needs hugo and the PaperMod submodule",
)
class HeadAssetRenderTests(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls) -> None:
        cls._directory = tempfile.TemporaryDirectory()
        cls.public = Path(cls._directory.name)
        try:
            subprocess.run(
                ["hugo", "--quiet", "--minify", "--source", str(ROOT), "--destination", str(cls.public)],
                check=True,
            )
        except BaseException:
            cls._directory.cleanup()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        cls._directory.cleanup()

    def test_built_site_passes(self) -> None:
        problems, checked = head.check_site(self.public)
        self.assertGreater(checked, 0)
        self.assertEqual([], problems)

    def test_blog_navigation_and_default_theme(self) -> None:
        destinations = {
            "https://openadapt.ai",
            "https://docs.openadapt.ai",
            "https://app.openadapt.ai",
            "https://openadapt.ai/download",
            "https://github.com/OpenAdaptAI/OpenAdapt",
        }
        for path in ("index.html", "about/index.html", "posts/sixty-web-app-upgrades/index.html"):
            with self.subTest(path=path):
                parser = AnchorParser()
                parser.feed((self.public / path).read_text(encoding="utf-8"))
                self.assertEqual("dark", parser.theme)
                self.assertLessEqual(destinations, parser.nav_links["Main"])
                self.assertLessEqual(destinations | {"/index.xml"}, parser.nav_links["Footer"])
                self.assertLessEqual({"/", "/archive/", "/tags/", "/about/"}, parser.nav_links["Main"])

    def rendered(self, path: str) -> AnchorParser:
        parser = AnchorParser()
        parser.feed((self.public / path / "index.html").read_text(encoding="utf-8"))
        return parser

    def test_featured_study_and_archive(self) -> None:
        home = self.rendered(".")
        self.assertEqual(
            ["/posts/openadapt-kernel/"],
            [a["href"] for a in home.anchors if a.get("data-event") == "study_open"],
        )
        self.assertIn("Featured study · OpenAdapt Kernel", home.text)
        self.assertIn("10 silent errors in 44 tasks with browser checks, 10 without", home.text)
        self.assertIn("increased token use by 39%", home.text)
        self.assertIn("5/24 runs with an active-tab check and 1/24", home.text)
        self.assertIn("22.5 seconds through the browser and 3.3 seconds through the API", home.text)
        self.assertIn("219 model calls in 36 runs. Replay used 10", home.text)
        self.assertIn("uvx --python 3.12 openadapt@latest quickstart", home.text)
        self.assertTrue(home.classes.isdisjoint({"oa-ticks", "oa-tags", "oa-dot", "oa-kicker"}))
        self.assertTrue(home.archive_tags)
        self.assertTrue(all(home.archive_tags))
        self.assertIn("gui-automation", " ".join(home.archive_tags))
        self.assertFalse(any(a["href"].startswith("/tags/") and a["href"] != "/tags/" for a in home.anchors))
        self.assertFalse((self.public / "posts/screenshots-are-not-state").exists())

    def test_withdrawn_comparison_is_not_published(self) -> None:
        self.assertFalse(list(self.public.rglob("study/*.json")))
        for path in (".", "posts/sixty-web-app-upgrades", "posts/the-500th-run"):
            with self.subTest(path=path):
                html = (self.public / path / "index.html").read_text()
                for obsolete in ("/study/", "data-asi", "oa-inspector", "repro.sh", "3fb27257dbc65e58"):
                    self.assertNotIn(obsolete, html)
                self.assertNotRegex(html, r"\bASI\b|0\.000977|60 web app upgrades")

        about = self.rendered("about")
        self.assertGreaterEqual(about.text.count("December 15, 2026"), 2)
        for slug in ("sixty-web-app-upgrades", "the-500th-run"):
            self.assertIn(f"/posts/{slug}/", [a["href"] for a in about.anchors])
            post = self.rendered(f"posts/{slug}")
            self.assertIn("Correction, December 15, 2026", post.text)
            self.assertIn("Updated Dec 15, 2026", post.text)
            self.assertIn("Silent errors were not independently measured", post.text)
        upgrade = self.rendered("posts/sixty-web-app-upgrades")
        self.assertIn("imported no OpenAdapt code", upgrade.text)
        self.assertIn("42 of 60 runs and stopped 18", upgrade.text)
        self.assertIn("41 of 42 initial matches passed again", upgrade.text)
        self.assertIn("excludes the promoted selectors and the silent-error flag", upgrade.text)
        self.assertTrue(any("clean_ui_drift_n60_results.json#L3936" in a["href"] for a in upgrade.anchors))

    def test_original_receipts_cover_verdicts_but_exclude_selectors_and_error_flags(self) -> None:
        upstream = ROOT / "scripts/benchmark_claims/upstream/clean_ui_drift_n60_results.json"
        workflows = json.loads(upstream.read_text())["workflows"]
        self.assertEqual(60, len(workflows))
        for row in workflows:
            with self.subTest(task=row["wf_id"]):
                result = row["arm4_commitjit"]
                receipt = result["ed25519_receipt"]
                payload = receipt["payload"]
                self.assertTrue(receipt["signature_b64"])
                canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
                self.assertEqual(receipt["sha256"], hashlib.sha256(canonical.encode()).hexdigest())
                self.assertEqual(row["wf_id"], payload["wf_id"])
                for key in ("verified", "warm_verified"):
                    self.assertEqual(result[key], payload[key])
                self.assertTrue(payload["v1_digest"] and payload["v2_digest"])
                self.assertNotIn("silent_error", payload)
                self.assertNotIn("promoted_selectors", payload)
                self.assertEqual(result["verified"], result["claimed_success"])

        for app, matches, stops, repeats in (
            ("gitea", 15, 0, 15), ("vikunja", 13, 2, 13),
            ("memos", 13, 2, 13), ("mealie", 1, 14, 0),
        ):
            results = [row["arm4_commitjit"] for row in workflows if row["app"] == app]
            self.assertEqual(matches, sum(r["verified"] for r in results))
            self.assertEqual(stops, sum(not r["claimed_success"] for r in results))
            self.assertEqual(repeats, sum(r["warm_verified"] for r in results))

    def test_healthadminbench_baselines_and_review_gauges(self) -> None:
        page = self.rendered("posts/healthadminbench-multi-tab-verification")
        for row in (
            "Active-tab experiment 17/24 11/24",
            "Second-tab experiment 14/24 10/24",
            "Unnecessary reviews 5/24 1/24",
            "Full completion 10/24 12/24",
            "Autonomous completion 5/24 11/24",
            "Silent errors 11/24 10/24",
        ):
            self.assertIn(row, page.text)
        self.assertIn("Autonomous completion 5/24 11/24", page.article_body)
        self.assertEqual(2, len(page.gauges))
        for count, width in zip((5, 1), page.gauges):
            self.assertAlmostEqual(68 * count / 24, width, places=4)

    def test_timing_samples_and_calibration(self) -> None:
        referral = self.rendered("posts/compiling-clicks-into-checked-api-calls")
        for label in (
            "Measure Browser API", "Median total time 22.5 s 3.3 s",
            "Timed runs 9 16", "Correct saves 18/18 18/18",
            "29 browser actions", "COMPLETED_UNVERIFIED", "REST record check",
            "Approval and durable recovery were off",
        ):
            self.assertIn(label, referral.text)
        self.assertIn("Timed runs 9 16", referral.article_body)
        self.assertNotRegex(referral.text, r"29 clicks|11[x×]|36\.5 s")
        replay = self.rendered("posts/the-500th-run")
        self.assertIn("Model calls 219 10", replay.text)
        self.assertIn("Stopped runs 19/36 2/36", replay.text)
        self.assertIn("Model calls 219 10", replay.article_body)
        self.assertIn("Run time 21.45 min 2.44 min", replay.text)
        self.assertIn("proof: simulated", replay.text)
        guard = self.rendered("posts/agentdojo-and-os-harm")
        self.assertIn("Calibrated AUROC 0.786 · 38/73 failures caught", guard.text)

    def test_review_and_deployment_limits(self) -> None:
        for path in ("about", "posts/human-sign-off-surfaces", "posts/openadapt-vs-uipath",
                     "posts/openadapt-vs-power-automate", "posts/openadapt-vs-autohotkey"):
            with self.subTest(path=path):
                page = self.rendered(path)
                self.assertIn("configure and test local masking", page.text.lower())
                self.assertIn("Cloud Self-Serve supports non-regulated test data only", page.text)
                self.assertIn("reviewed local or VPC deployment", page.text)
                self.assertNotIn("oa-cta__seal", page.classes)
                if "openadapt-vs-" in path:
                    self.assertNotIn("oa-article-plate", page.classes)
        review = self.rendered("posts/human-sign-off-surfaces")
        self.assertIn("Prepare receives masked proposals", review.text)
        self.assertIn("Signing requires a configured key", review.text)
        self.assertIn("unsigned digest", review.text)
        self.assertIn("including a stop for review", review.text)
        self.assertNotIn("--allow-run", review.text)

    def test_blog_links_x_with_the_x_icon(self) -> None:
        # PaperMod titles a social icon after its name and draws the icon the
        # name selects. The blog's header showed the retired Twitter bird,
        # titled "Twitter", for the x.com account.
        parser = AnchorParser()
        parser.feed((self.public / "index.html").read_text(encoding="utf-8"))
        social = [a for a in parser.anchors if "me" in a.get("rel", "").split()]
        x_links = [a for a in social if urlparse(a.get("href", "")).netloc.lower() in X_HOSTS]
        self.assertEqual(1, len(x_links), social)
        self.assertEqual("X", x_links[0].get("title"))


if __name__ == "__main__":
    unittest.main()
