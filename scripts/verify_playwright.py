"""Local Playwright verification for the Rich to Zero Astro blog.

Usage: start `npm run preview -- --host 127.0.0.1 --port 4321`, then run this file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SITE_URL", "http://127.0.0.1:4321")
OUT = Path("screenshots")
OUT.mkdir(exist_ok=True)

results: dict[str, object] = {}
console_errors: list[str] = []
page_errors: list[str] = []
failed_requests: list[str] = []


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


def calc_snapshot(page) -> dict[str, str]:
    keys = [
        "principal",
        "principal-exact",
        "gross-monthly",
        "net-monthly",
        "annual-tax",
        "effective-tax",
        "coverage",
        "coverage-summary",
        "summary",
        "fifty",
    ]
    data = {
        key: page.locator(f'[data-result="{key}"]').inner_text().strip() for key in keys
    }
    data["target_input"] = page.locator("#calc-target").input_value()
    data["yield_input"] = page.locator("#calc-yield").input_value()
    data["exempt_input"] = page.locator("#calc-exempt").input_value()
    data["bar_width"] = page.locator('[data-result="bar"]').evaluate(
        "el => el.style.width"
    )
    return data


def check_overflow(page, label: str) -> int:
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    results[f"{label}_overflow_px"] = overflow
    return overflow


def load_all_images(page) -> None:
    """Scroll through the page so lazy-loaded images are painted before full-page shots."""
    page.evaluate(
        """async () => {
          const html = document.documentElement;
          const prev = html.style.scrollBehavior;
          html.style.scrollBehavior = 'auto';
          const step = Math.max(window.innerHeight * 0.8, 400);
          for (let y = 0; y < document.body.scrollHeight; y += step) {
            window.scrollTo(0, y);
            await new Promise((r) => setTimeout(r, 80));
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
    page.wait_for_timeout(300)


def screenshot_element(page, selector: str, path: Path) -> None:
    """Element screenshot without the sticky header / skip link bleeding into the crop."""
    page.evaluate(
        """() => {
          const style = document.createElement('style');
          style.id = 'playwright-shot-hide-fixed';
          style.textContent = '.site-header { visibility: hidden !important; } .skip-link { display: none !important; }';
          document.head.appendChild(style);
        }"""
    )
    page.locator(selector).scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.locator(selector).screenshot(path=str(path))
    page.evaluate("document.getElementById('playwright-shot-hide-fixed')?.remove()")
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(120)


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])

    # ---------- Desktop, light ----------
    context = browser.new_context(
        viewport={"width": 1280, "height": 900},
        locale="ko-KR",
        color_scheme="light",
    )
    page = context.new_page()
    attach_listeners(page)

    page.goto(f"{BASE}/", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(600)
    results["home_title"] = page.locator("h1").inner_text()
    results["home_cards"] = page.locator(".post-card").count()
    results["home_first_card_title"] = page.locator(".post-card-title").first.inner_text()
    check_overflow(page, "home_desktop_1280")
    load_all_images(page)
    page.screenshot(path=str(OUT / "home-desktop-1280.png"), full_page=True)
    page.screenshot(path=str(OUT / "home-hero-desktop-1280.png"), full_page=False)

    category_counts = {}
    for category in ("money", "life", "travel", "ai"):
        page.goto(f"{BASE}/category/{category}/", wait_until="networkidle")
        page.wait_for_timeout(300)
        results[f"category_{category}_title"] = page.locator("h1").inner_text()
        category_counts[category] = page.locator(".post-card").count()
        check_overflow(page, f"category_{category}_desktop_1280")
        load_all_images(page)
        page.screenshot(
            path=str(OUT / f"category-{category}-desktop-1280.png"), full_page=True
        )
    results["category_cards"] = category_counts

    page.goto(f"{BASE}/about/", wait_until="networkidle")
    page.wait_for_timeout(300)
    results["about_title"] = page.locator("h1").inner_text()
    check_overflow(page, "about_desktop_1280")
    load_all_images(page)
    page.screenshot(path=str(OUT / "about-desktop-1280.png"), full_page=True)

    page.goto(f"{BASE}/posts/01-why-rich-to-zero/", wait_until="networkidle")
    page.wait_for_timeout(300)
    results["post01_title"] = page.locator("h1").inner_text()
    results["post01_toc_links"] = page.locator(".toc-link").count()
    load_all_images(page)
    page.screenshot(path=str(OUT / "post-01-desktop-1280.png"), full_page=True)

    page.goto(f"{BASE}/posts/03-jangheung-chamsutgama-guide/", wait_until="networkidle")
    page.wait_for_timeout(300)
    results["post03_title"] = page.locator("h1").inner_text()
    load_all_images(page)
    page.screenshot(path=str(OUT / "post-03-desktop-1280.png"), full_page=True)

    # ---------- Post 02 + widget interaction ----------
    page.goto(f"{BASE}/posts/02-mortgage-covered-call-hedge/", wait_until="networkidle")
    page.wait_for_timeout(300)
    results["post02_title"] = page.locator("h1").inner_text()
    results["post02_toc_links"] = page.locator(".toc-link").count()
    check_overflow(page, "post02_desktop_1280")
    load_all_images(page)
    page.screenshot(path=str(OUT / "post-02-desktop-1280.png"), full_page=True)

    screenshot_element(page, "[data-hedge-calc]", OUT / "widget-default-1280.png")
    results["calc_initial"] = calc_snapshot(page)

    page.locator("#calc-target").fill("500000")
    page.wait_for_timeout(200)
    results["calc_target_500k"] = calc_snapshot(page)
    screenshot_element(page, "[data-hedge-calc]", OUT / "widget-target-50man-1280.png")

    page.locator('[data-preset="loan"]').click()
    page.wait_for_timeout(200)
    results["calc_after_preset_loan"] = calc_snapshot(page)

    page.locator('[data-calc="yield"][data-calc-range]').evaluate(
        "(el) => { el.value = '20'; el.dispatchEvent(new Event('input', { bubbles: true })); }"
    )
    page.wait_for_timeout(200)
    results["calc_yield_20"] = calc_snapshot(page)

    page.locator('[data-calc="exempt"][data-calc-range]').evaluate(
        "(el) => { el.value = '0'; el.dispatchEvent(new Event('input', { bubbles: true })); }"
    )
    page.locator('[data-calc="exempt"][data-calc-number]').fill("0")
    page.wait_for_timeout(200)
    results["calc_exempt_0"] = calc_snapshot(page)

    page.locator("[data-calc-reset]").click()
    page.wait_for_timeout(200)
    results["calc_after_reset"] = calc_snapshot(page)

    page.locator('[data-preset="500000"]').click()
    page.wait_for_timeout(200)
    results["calc_preset_500k"] = calc_snapshot(page)

    page.locator("[data-calc-reset]").click()
    page.wait_for_timeout(200)

    # ---------- Dark mode ----------
    page.locator("#theme-toggle").click()
    page.wait_for_timeout(500)
    results["theme_after_toggle"] = page.evaluate("document.documentElement.dataset.theme")
    results["theme_toggle_pressed"] = page.locator("#theme-toggle").get_attribute(
        "aria-pressed"
    )
    load_all_images(page)
    page.screenshot(path=str(OUT / "post-02-dark-1280.png"), full_page=True)
    screenshot_element(page, "[data-hedge-calc]", OUT / "widget-dark-1280.png")

    page.goto(f"{BASE}/", wait_until="networkidle")
    page.wait_for_timeout(500)
    results["theme_persisted_on_home"] = page.evaluate(
        "document.documentElement.dataset.theme"
    )
    load_all_images(page)
    page.screenshot(path=str(OUT / "home-dark-1280.png"), full_page=True)

    context.close()

    # ---------- Mobile 375 ----------
    mobile = browser.new_context(
        viewport={"width": 375, "height": 812},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
        locale="ko-KR",
        color_scheme="light",
    )
    mpage = mobile.new_page()
    attach_listeners(mpage)

    mpage.goto(f"{BASE}/", wait_until="networkidle")
    mpage.evaluate("document.fonts.ready")
    mpage.wait_for_timeout(600)
    results["mobile_home_cards"] = mpage.locator(".post-card").count()
    check_overflow(mpage, "home_mobile_375")
    load_all_images(mpage)
    mpage.screenshot(path=str(OUT / "home-mobile-375.png"), full_page=True)
    mpage.screenshot(path=str(OUT / "home-hero-mobile-375.png"), full_page=False)

    for category in ("money", "life", "travel", "ai"):
        mpage.goto(f"{BASE}/category/{category}/", wait_until="networkidle")
        mpage.wait_for_timeout(300)
        check_overflow(mpage, f"category_{category}_mobile_375")
        load_all_images(mpage)
        mpage.screenshot(
            path=str(OUT / f"category-{category}-mobile-375.png"), full_page=True
        )

    mpage.goto(f"{BASE}/posts/02-mortgage-covered-call-hedge/", wait_until="networkidle")
    mpage.wait_for_timeout(300)
    check_overflow(mpage, "post02_mobile_375")
    load_all_images(mpage)
    mpage.screenshot(path=str(OUT / "post-02-mobile-375.png"), full_page=True)
    screenshot_element(mpage, "[data-hedge-calc]", OUT / "widget-mobile-375.png")

    mpage.goto(f"{BASE}/about/", wait_until="networkidle")
    mpage.wait_for_timeout(300)
    check_overflow(mpage, "about_mobile_375")
    load_all_images(mpage)
    mpage.screenshot(path=str(OUT / "about-mobile-375.png"), full_page=True)

    mpage.goto(f"{BASE}/posts/03-jangheung-chamsutgama-guide/", wait_until="networkidle")
    mpage.wait_for_timeout(300)
    check_overflow(mpage, "post03_mobile_375")
    load_all_images(mpage)
    mpage.screenshot(path=str(OUT / "post-03-mobile-375.png"), full_page=True)

    mobile.close()
    browser.close()

results["console_errors"] = console_errors
results["page_errors"] = page_errors
results["failed_requests"] = failed_requests

print(json.dumps(results, ensure_ascii=False, indent=2))

with open(OUT / "verification-results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
