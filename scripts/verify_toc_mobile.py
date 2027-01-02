"""Playwright verification for the mobile collapsible table of contents.

Checks the post layout at mobile 390x844 (light/dark) and desktop 1280x800:
  - mobile: <details class="toc-collapse"> is at the top of the article (below the
    hero, above the first heading), starts collapsed, opens/closes on tap, and its
    links jump to the section anchors;
  - mobile: the sidebar TOC card is hidden (no duplicate), author card stays;
  - desktop: the sidebar TOC card is visible on the right, the collapsible one hidden;
  - no console/page errors and no horizontal overflow on any viewport;
  - a post with fewer than 2 headings renders neither TOC (checked separately).

Usage: `npm run build && npm run preview -- --host 127.0.0.1 --port 4321 &`, then
`python3 scripts/verify_toc_mobile.py`.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SITE_URL", "http://127.0.0.1:4321")
SLUG = os.environ.get("POST_SLUG", "04-custom-domain-blog-build")
POST_URL = f"{BASE}/posts/{SLUG}/"
OUT = Path("screenshots")
OUT.mkdir(exist_ok=True)

console_errors: list[str] = []
page_errors: list[str] = []
failed_requests: list[str] = []
results: dict[str, object] = {}
failures: list[str] = []


def check(name: str, condition: bool, detail: object = None) -> None:
    results[name] = {"pass": bool(condition), "detail": detail}
    if not condition:
        failures.append(f"{name}: {detail}")


def attach_listeners(page) -> None:
    page.on(
        "console",
        lambda msg: console_errors.append(f"{msg.type}: {msg.text}")
        if msg.type == "error"
        else None,
    )
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "requestfailed",
        lambda req: failed_requests.append(f"{req.url} :: {req.failure}"),
    )


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


def load_all_images(page) -> None:
    page.evaluate(
        """async () => {
          const html = document.documentElement;
          const prev = html.style.scrollBehavior;
          html.style.scrollBehavior = 'auto';
          const step = Math.max(window.innerHeight * 0.8, 400);
          for (let y = 0; y < document.body.scrollHeight; y += step) {
            window.scrollTo(0, y);
            await new Promise((r) => setTimeout(r, 60));
          }
          window.scrollTo(0, 0);
          html.style.scrollBehavior = prev;
          await Promise.all(
            Array.from(document.images)
              .filter((img) => !img.complete)
              .map(
                (img) =>
                  new Promise((resolve) => {
                    img.addEventListener('load', resolve, { once: true });
                    img.addEventListener('error', resolve, { once: true });
                    setTimeout(resolve, 1500);
                  }),
              ),
          );
        }"""
    )
    page.wait_for_timeout(250)


def wait_fonts(page) -> None:
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(400)


def run_mobile(browser, scheme: str) -> None:
    tag = f"mobile_{scheme}"
    ctx = browser.new_context(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
        locale="ko-KR",
        color_scheme="light",
    )
    page = ctx.new_page()
    attach_listeners(page)
    page.goto(POST_URL, wait_until="networkidle")
    wait_fonts(page)

    page.evaluate(
        "(theme) => { document.documentElement.dataset.theme = theme; }", scheme
    )
    page.wait_for_timeout(300)
    load_all_images(page)

    details = page.locator("details.toc-collapse")
    check(f"{tag}_collapse_count", details.count() == 1, details.count())
    check(f"{tag}_collapse_visible", details.is_visible(), None)
    check(
        f"{tag}_collapse_starts_closed",
        details.evaluate("el => el.open") is False,
        details.evaluate("el => el.open"),
    )

    # Summary shows the label and the closed hint.
    summary_text = page.locator(".toc-collapse__summary").inner_text()
    check(
        f"{tag}_summary_text",
        "이 글의 목차" in summary_text and "보기" in summary_text and "접기" not in summary_text,
        summary_text.replace("\n", " / "),
    )

    # Collapsed: the list is not visible yet.
    collapse_link = page.locator("details.toc-collapse .toc-link").first
    check(f"{tag}_links_hidden_when_closed", not collapse_link.is_visible(), None)

    # Geometry: below the hero image, above the first heading inside the article body.
    geo = page.evaluate(
        """() => {
          const box = (sel) => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return { top: r.top + window.scrollY, bottom: r.bottom + window.scrollY,
                     left: r.left, right: r.right, width: r.width, height: r.height };
          };
          const firstHeading = Array.from(document.querySelectorAll('.prose h2, .prose h3'))
            .map(el => ({ tag: el.tagName, text: el.textContent.trim(), top: el.getBoundingClientRect().top + window.scrollY }))
            .sort((a, b) => a.top - b.top)[0] || null;
          return {
            hero: box('.post-hero'),
            details: box('details.toc-collapse'),
            prose: box('.prose'),
            firstHeading,
            collapseDisplay: getComputedStyle(document.querySelector('details.toc-collapse')).display,
            asideTocDisplay: (() => { const el = document.querySelector('.post-aside .toc-card'); return el ? getComputedStyle(el).display : 'absent'; })(),
            asideTocVisible: (() => { const el = document.querySelector('.post-aside .toc-card'); if (!el) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; })(),
            authorVisible: (() => { const el = document.querySelector('.post-aside .author-card'); if (!el) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; })(),
            collapseCount: document.querySelectorAll('.toc-collapse').length,
            asideTocLinks: document.querySelectorAll('.post-aside .toc-link').length,
            collapseLinks: document.querySelectorAll('.toc-collapse .toc-link').length,
          };
        }"""
    )
    results[f"{tag}_geometry"] = geo
    check(
        f"{tag}_below_hero",
        geo["details"]["top"] >= geo["hero"]["bottom"] - 1,
        {"details_top": geo["details"]["top"], "hero_bottom": geo["hero"]["bottom"]},
    )
    check(
        f"{tag}_above_first_heading",
        geo["firstHeading"] is not None
        and geo["details"]["bottom"] <= geo["firstHeading"]["top"] + 1,
        {
            "details_bottom": geo["details"]["bottom"],
            "first_heading_top": geo["firstHeading"]["top"] if geo["firstHeading"] else None,
            "first_heading": geo["firstHeading"]["text"] if geo["firstHeading"] else None,
        },
    )
    check(
        f"{tag}_before_prose",
        geo["details"]["top"] < geo["prose"]["top"],
        {"details_top": geo["details"]["top"], "prose_top": geo["prose"]["top"]},
    )
    check(f"{tag}_aside_toc_hidden", geo["asideTocVisible"] is False, geo["asideTocDisplay"])
    check(f"{tag}_author_card_kept", geo["authorVisible"] is True, None)
    check(
        f"{tag}_no_duplicate_visible_toc",
        geo["collapseCount"] == 1 and not geo["asideTocVisible"],
        {"collapseCount": geo["collapseCount"], "asideTocVisible": geo["asideTocVisible"]},
    )
    check(
        f"{tag}_link_counts_match",
        geo["collapseLinks"] == geo["asideTocLinks"] and geo["collapseLinks"] >= 2,
        {"collapseLinks": geo["collapseLinks"], "asideTocLinks": geo["asideTocLinks"]},
    )

    # Screenshot: closed state at the top of the article.
    page.screenshot(path=str(OUT / f"toc-mobile-390-{scheme}-closed.png"))

    # Open on tap.
    page.locator(".toc-collapse__summary").click()
    page.wait_for_timeout(350)
    check(
        f"{tag}_opens_on_tap",
        details.evaluate("el => el.open") is True and collapse_link.is_visible(),
        details.evaluate("el => el.open"),
    )
    open_text = page.locator(".toc-collapse__summary").inner_text()
    check(
        f"{tag}_summary_switches_to_close",
        "접기" in open_text and "보기" not in open_text,
        open_text.replace("\n", " / "),
    )
    open_geo = page.evaluate(
        """() => {
          const d = document.querySelector('details.toc-collapse').getBoundingClientRect();
          const p = document.querySelector('.prose').getBoundingClientRect();
          return { detailsBottom: d.bottom, proseTop: p.top, viewport: window.innerWidth };
        }"""
    )
    results[f"{tag}_open_geometry"] = open_geo
    check(
        f"{tag}_expanded_stays_before_prose",
        open_geo["detailsBottom"] <= open_geo["proseTop"] + 1,
        open_geo,
    )
    # Tap targets: each link should be at least 28px tall and inside the card.
    link_metrics = page.evaluate(
        """() => Array.from(document.querySelectorAll('details.toc-collapse .toc-link')).map(a => {
            const r = a.getBoundingClientRect();
            const card = document.querySelector('details.toc-collapse').getBoundingClientRect();
            return { text: a.textContent.trim(), h: Math.round(r.height), w: Math.round(r.width),
                     inside: r.left >= card.left - 1 && r.right <= card.right + 1 };
        })"""
    )
    results[f"{tag}_link_metrics"] = link_metrics
    check(
        f"{tag}_tap_targets",
        all(m["h"] >= 28 and m["w"] >= 150 and m["inside"] for m in link_metrics),
        link_metrics,
    )
    # Frame the expanded card just below the sticky header so the whole list is visible.
    page.evaluate(
        """() => {
          const d = document.querySelector('details.toc-collapse');
          const header = document.querySelector('.site-header');
          const hb = header ? header.getBoundingClientRect().height : 0;
          window.scrollTo(0, d.getBoundingClientRect().top + window.scrollY - hb - 14);
        }"""
    )
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / f"toc-mobile-390-{scheme}-open.png"))
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(250)

    # Follow a link: the page scrolls to that section, heading clears the sticky header.
    target_link = page.locator("details.toc-collapse .toc-link").nth(2)
    target_slug = target_link.get_attribute("href")
    target_text = target_link.inner_text().strip()
    target_link.click()
    page.wait_for_timeout(900)
    jump = page.evaluate(
        """(slug) => {
          const id = decodeURIComponent(slug.slice(1));
          const el = document.getElementById(id);
          const header = document.querySelector('.site-header');
          const headerBottom = header ? header.getBoundingClientRect().bottom : 0;
          if (!el) return { found: false };
          const r = el.getBoundingClientRect();
          return { found: true, hash: decodeURIComponent(location.hash), rawHash: location.hash, scrollY: Math.round(window.scrollY),
                   headingTop: Math.round(r.top), headerBottom: Math.round(headerBottom),
                   headingText: el.textContent.trim() };
        }""",
        target_slug,
    )
    results[f"{tag}_anchor_jump"] = jump
    check(
        f"{tag}_anchor_jump",
        jump.get("found") is True
        and jump.get("hash") == target_slug
        and jump.get("scrollY", 0) > 100
        and jump.get("headingTop", -999) >= jump.get("headerBottom", 0) - 2,
        {"target": target_slug, "target_text": target_text, **jump},
    )

    # Back to top, collapse again.
    page.evaluate("document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, 0);")
    page.wait_for_timeout(250)
    page.locator(".toc-collapse__summary").click()
    page.wait_for_timeout(350)
    check(
        f"{tag}_closes_on_tap",
        details.evaluate("el => el.open") is False and not collapse_link.is_visible(),
        details.evaluate("el => el.open"),
    )

    ov = overflow(page)
    results[f"{tag}_overflow_px"] = ov
    check(f"{tag}_no_horizontal_overflow", ov <= 0, ov)
    ctx.close()


def run_desktop(browser, scheme: str) -> None:
    tag = f"desktop_{scheme}"
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 800},
        locale="ko-KR",
        color_scheme="light",
    )
    page = ctx.new_page()
    attach_listeners(page)
    page.goto(POST_URL, wait_until="networkidle")
    wait_fonts(page)
    page.evaluate(
        "(theme) => { document.documentElement.dataset.theme = theme; }", scheme
    )
    page.wait_for_timeout(300)
    load_all_images(page)

    info = page.evaluate(
        """() => {
          const visible = (sel) => { const el = document.querySelector(sel); if (!el) return false;
            const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
            return r.width > 0 && r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden'; };
          const box = (sel) => { const el = document.querySelector(sel); if (!el) return null;
            const r = el.getBoundingClientRect(); return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, height: r.height }; };
          return {
            collapseVisible: visible('details.toc-collapse'),
            collapseDisplay: getComputedStyle(document.querySelector('details.toc-collapse')).display,
            asideTocVisible: visible('.post-aside .toc-card'),
            tocCard: box('.post-aside .toc-card'),
            content: box('.post-content'),
            postLayout: box('.post-layout'),
            asidePosition: getComputedStyle(document.querySelector('.post-aside')).position,
            tocLinks: document.querySelectorAll('.post-aside .toc-card .toc-link').length,
            tocTitle: document.querySelector('.post-aside .toc-card .aside-title')?.textContent.trim(),
            viewport: window.innerWidth,
          };
        }"""
    )
    results[f"{tag}_layout"] = info
    check(f"{tag}_collapse_hidden", info["collapseVisible"] is False, info["collapseDisplay"])
    check(f"{tag}_aside_toc_visible", info["asideTocVisible"] is True, None)
    check(
        f"{tag}_aside_toc_on_right_of_content",
        info["tocCard"]["left"] >= info["content"]["right"] - 1
        and info["tocCard"]["right"] <= info["viewport"],
        {"toc_left": info["tocCard"]["left"], "content_right": info["content"]["right"]},
    )
    check(f"{tag}_aside_sticky", info["asidePosition"] == "sticky", info["asidePosition"])
    check(
        f"{tag}_toc_title",
        info["tocTitle"] == "이 글의 목차" and info["tocLinks"] >= 2,
        {"title": info["tocTitle"], "links": info["tocLinks"]},
    )

    ov = overflow(page)
    results[f"{tag}_overflow_px"] = ov
    check(f"{tag}_no_horizontal_overflow", ov <= 0, ov)
    # Scroll to the article body: sidebar TOC on the right, no collapsible TOC at the top.
    page.evaluate(
        """() => {
          const el = document.querySelector('.post-layout');
          const header = document.querySelector('.site-header');
          const hb = header ? header.getBoundingClientRect().height : 0;
          window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - hb - 14);
        }"""
    )
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / f"toc-desktop-1280-{scheme}.png"))
    ctx.close()


def run_sweep(browser) -> None:
    """Every post: mobile gets one collapsed TOC at the top and no sidebar TOC;
    desktop gets the sidebar TOC only."""
    slugs = json.loads(os.environ.get("POST_SLUGS", "[]")) or [
        "01-why-rich-to-zero",
        "02-mortgage-covered-call-hedge",
        "03-jangheung-chamsutgama-guide",
        "04-custom-domain-blog-build",
        "05-die-with-zero-to-rich-to-zero",
    ]
    per: dict[str, object] = {}
    for scheme, viewport in (("mobile", {"width": 390, "height": 844}), ("desktop", {"width": 1280, "height": 800})):
        ctx = browser.new_context(viewport=viewport, locale="ko-KR")
        page = ctx.new_page()
        attach_listeners(page)
        for slug in slugs:
            page.goto(f"{BASE}/posts/{slug}/", wait_until="networkidle")
            page.wait_for_timeout(200)
            info = page.evaluate(
                """() => {
                  const vis = (el) => { if (!el) return false; const r = el.getBoundingClientRect();
                    const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.display !== 'none'; };
                  const d = document.querySelector('details.toc-collapse');
                  const aside = document.querySelector('.post-aside .toc-card');
                  const firstHeading = Array.from(document.querySelectorAll('.prose h2, .prose h3'))
                    .map(el => el.getBoundingClientRect().top + window.scrollY).sort((a,b)=>a-b)[0];
                  return {
                    collapseVisible: vis(d), open: d ? d.open : null,
                    collapseLinks: d ? d.querySelectorAll('.toc-link').length : 0,
                    collapseBeforeHeading: d ? (d.getBoundingClientRect().bottom + window.scrollY) <= firstHeading + 1 : null,
                    asideTocVisible: vis(aside),
                    asideLinks: aside ? aside.querySelectorAll('.toc-link').length : 0,
                    asideRightOfContent: aside && document.querySelector('.post-content')
                      ? aside.getBoundingClientRect().left >= document.querySelector('.post-content').getBoundingClientRect().right - 1 : null,
                    overflow: document.documentElement.scrollWidth - window.innerWidth,
                  };
                }"""
            )
            per[f"{scheme}:{slug}"] = info
            if scheme == "mobile":
                ok = (
                    info["collapseVisible"] is True
                    and info["open"] is False
                    and info["asideTocVisible"] is False
                    and info["collapseBeforeHeading"] is True
                    and info["collapseLinks"] == info["asideLinks"]
                    and info["collapseLinks"] >= 2
                    and info["overflow"] <= 0
                )
            else:
                ok = (
                    info["collapseVisible"] is False
                    and info["asideTocVisible"] is True
                    and info["asideRightOfContent"] is True
                    and info["asideLinks"] >= 2
                    and info["overflow"] <= 0
                )
            check(f"sweep_{scheme}_{slug}", ok, info)
        ctx.close()
    results["sweep"] = per



with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    run_desktop(browser, "light")
    run_desktop(browser, "dark")
    run_mobile(browser, "light")
    run_mobile(browser, "dark")
    run_sweep(browser)
    browser.close()

results["console_errors"] = console_errors
results["page_errors"] = page_errors
results["failed_requests"] = failed_requests
results["failures"] = failures
check("console_errors_zero", len(console_errors) == 0, console_errors)
check("page_errors_zero", len(page_errors) == 0, page_errors)

print(json.dumps(results, ensure_ascii=False, indent=2))
(OUT / "toc-mobile-verification.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("\nFAILURES:", len(failures))
for f in failures:
    print(" -", f)
sys.exit(1 if failures else 0)
