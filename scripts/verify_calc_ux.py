"""Targeted Playwright checks for the post-02 hedge calculator UX update.

Covers: thousands separators on number inputs, type presets (yield + exempt),
guide copy, mobile 375px light/dark, desktop light/dark, console errors and
horizontal overflow. Start `npm run preview -- --host 127.0.0.1 --port 4321`
first, then run this file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SITE_URL", "http://127.0.0.1:4321")
POST = f"{BASE}/posts/02-mortgage-covered-call-hedge/"
OUT = Path("screenshots/ux")
OUT.mkdir(parents=True, exist_ok=True)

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


def hide_sticky_header(page) -> None:
    page.evaluate(
        """() => {
          const style = document.createElement('style');
          style.id = 'pw-hide-fixed';
          style.textContent = '.site-header { visibility: hidden !important; } .skip-link { display: none !important; }';
          document.head.appendChild(style);
        }"""
    )


def show_sticky_header(page) -> None:
    page.evaluate("document.getElementById('pw-hide-fixed')?.remove()")


def shot_widget(page, name: str) -> None:
    hide_sticky_header(page)
    loc = page.locator("[data-hedge-calc]")
    loc.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    loc.screenshot(path=str(OUT / name))
    show_sticky_header(page)


def calc_snapshot(page) -> dict:
    data = {}
    for key in [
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
    ]:
        data[key] = page.locator(f'[data-result="{key}"]').inner_text().strip()
    for name in ["loan", "target", "yield", "exempt"]:
        data[f"{name}_input"] = page.locator(f"#calc-{name}").input_value()
    data["presets_pressed"] = page.evaluate(
        """() => Array.from(document.querySelectorAll('[data-type-preset]'))
            .map(b => ({name: b.querySelector('.calc-type-chip__name').textContent.trim(),
                        pressed: b.getAttribute('aria-pressed')}))"""
    )
    return data


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])

    # ---------- Desktop light ----------
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 900},
        locale="ko-KR",
        color_scheme="light",
    )
    page = ctx.new_page()
    attach_listeners(page)
    page.goto(POST, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(400)

    results["post_title"] = page.locator("h1").inner_text().strip()
    results["has_hanacard_product_name"] = "하나아파트론" in page.content()
    results["desktop_overflow_px"] = overflow(page)
    results["calc_initial"] = calc_snapshot(page)
    results["guides"] = page.locator(".calc-guide").all_inner_texts()
    results["guide_count"] = page.locator(".calc-guide").count()
    results["type_presets"] = page.locator(".calc-type-chip").all_inner_texts()
    results["type_preset_count"] = page.locator(".calc-type-chip").count()
    results["widget_box"] = page.locator("[data-hedge-calc]").bounding_box()
    results["controls_box"] = page.locator(".hedge-calc__controls").bounding_box()
    results["results_box"] = page.locator(".hedge-calc__results").bounding_box()
    shot_widget(page, "widget-desktop-light-default.png")
    page.screenshot(path=str(OUT / "post02-desktop-light-1280.png"), full_page=True)

    # --- Preset clicks ---
    preset_results = {}
    for idx, label in enumerate(["국내 커버드콜", "국내 고배당 ETF", "미국 커버드콜/배당"]):
        btn = page.locator(".calc-type-chip").filter(has_text=label)
        btn.click()
        page.wait_for_timeout(200)
        preset_results[label] = calc_snapshot(page)
    results["calc_after_type_presets"] = preset_results
    shot_widget(page, "widget-desktop-light-us-preset.png")

    # back to domestic covered call
    page.locator(".calc-type-chip").filter(has_text="국내 커버드콜").click()
    page.wait_for_timeout(150)
    results["calc_after_covered_call_preset"] = calc_snapshot(page)

    # --- Comma formatting: fill / type / backspace ---
    target = page.locator("#calc-target")
    target.fill("600000")
    page.wait_for_timeout(150)
    results["after_fill_target_600000"] = {
        "value": target.input_value(),
        "snapshot": calc_snapshot(page),
    }
    target.fill("")
    target.press_sequentially("600000")
    page.wait_for_timeout(150)
    results["after_type_target_600000"] = {
        "value": target.input_value(),
        "snapshot": calc_snapshot(page),
    }
    target.press("Backspace")
    page.wait_for_timeout(150)
    results["after_backspace_target"] = {
        "value": target.input_value(),
        "snapshot": calc_snapshot(page),
    }

    loan = page.locator("#calc-loan")
    loan.fill("1234567")
    loan.blur()
    page.wait_for_timeout(150)
    results["loan_after_fill_blur"] = {
        "value": loan.input_value(),
        "snapshot": calc_snapshot(page),
    }

    yld = page.locator("#calc-yield")
    yld.fill("12.5")
    page.wait_for_timeout(150)
    results["yield_after_fill_12_5"] = {
        "value": yld.input_value(),
        "snapshot": calc_snapshot(page),
    }

    # Slider sync formats the paired number input too
    page.locator('[data-calc="target"][data-calc-range]').evaluate(
        "(el) => { el.value = '500000'; el.dispatchEvent(new Event('input', { bubbles: true })); }"
    )
    page.wait_for_timeout(150)
    results["target_after_range_500000"] = {
        "value": page.locator("#calc-target").input_value(),
        "snapshot": calc_snapshot(page),
    }

    # Reset
    page.locator("[data-calc-reset]").click()
    page.wait_for_timeout(150)
    results["calc_after_reset"] = calc_snapshot(page)

    # Preset click then reset check on desktop done; screenshot default again after reset
    shot_widget(page, "widget-desktop-light-reset.png")

    # --- Desktop dark ---
    page.locator("#theme-toggle").click()
    page.wait_for_timeout(400)
    results["desktop_theme"] = page.evaluate("document.documentElement.dataset.theme")
    shot_widget(page, "widget-desktop-dark-default.png")
    page.locator(".calc-type-chip").filter(has_text="국내 고배당 ETF").click()
    page.wait_for_timeout(200)
    shot_widget(page, "widget-desktop-dark-dividend-preset.png")
    results["desktop_dark_after_preset"] = calc_snapshot(page)
    ctx.close()

    # ---------- Mobile 375 light ----------
    for scheme in ["light", "dark"]:
        mobile = browser.new_context(
            viewport={"width": 375, "height": 812},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            color_scheme=scheme,
        )
        mpage = mobile.new_page()
        attach_listeners(mpage)
        mpage.goto(POST, wait_until="networkidle")
        mpage.evaluate("document.fonts.ready")
        mpage.wait_for_timeout(400)
        results[f"mobile_{scheme}_overflow_px"] = overflow(mpage)
        results[f"mobile_{scheme}_theme"] = mpage.evaluate(
            "document.documentElement.dataset.theme"
        )
        results[f"mobile_{scheme}_calc_initial"] = calc_snapshot(mpage)
        results[f"mobile_{scheme}_guides_visible"] = mpage.locator(".calc-guide").first.is_visible()
        results[f"mobile_{scheme}_widget_box"] = mpage.locator("[data-hedge-calc]").bounding_box()
        shot_widget(mpage, f"widget-mobile-375-{scheme}-default.png")
        mpage.locator(".calc-type-chip").filter(has_text="미국 커버드콜/배당").click()
        mpage.wait_for_timeout(250)
        results[f"mobile_{scheme}_after_preset"] = calc_snapshot(mpage)
        shot_widget(mpage, f"widget-mobile-375-{scheme}-preset.png")
        if scheme == "light":
            mpage.screenshot(path=str(OUT / "post02-mobile-375-light.png"), full_page=True)
        else:
            mpage.screenshot(path=str(OUT / "post02-mobile-375-dark.png"), full_page=True)
        mobile.close()

    browser.close()

results["console_errors"] = console_errors
results["page_errors"] = page_errors
results["failed_requests"] = failed_requests

print(json.dumps(results, ensure_ascii=False, indent=2))
with open(OUT / "verify-calc-ux.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
