"""Every page x every viewport: no horizontal overflow, and no visual change."""

from __future__ import annotations

import pytest
from playwright.sync_api import Browser

from pages import PUBLIC_PAGES, VIEWPORTS, page_slug
from visual import check_screenshot

_PAGES = [(page_slug(p), p) for p in PUBLIC_PAGES]


@pytest.mark.parametrize("page_name,path", _PAGES)
@pytest.mark.parametrize("viewport_name,width,height", VIEWPORTS)
def test_page_responsive(live_server: str, browser_instance: Browser, page_name: str,
                         path: str, viewport_name: str, width: int, height: int) -> None:
    context = browser_instance.new_context(viewport={"width": width, "height": height})
    page = context.new_page()
    try:
        page.goto(f"{live_server}{path}", wait_until="networkidle")
        scroll_width = page.evaluate("document.documentElement.scrollWidth")
        assert scroll_width <= width + 1, (
            f"Horizontal overflow on {path} @ {viewport_name}: {scroll_width}px > {width}px")
        check_screenshot(page, f"{page_name}-{viewport_name}")
    finally:
        context.close()


def test_sections_reveal_on_scroll(live_server: str, browser_instance: Browser) -> None:
    # The page starts its sections hidden; if the script broke, they would stay so.
    page = browser_instance.new_page(viewport={"width": 1280, "height": 720})
    try:
        page.goto(live_server, wait_until="networkidle")
        page.locator("#reservar").scroll_into_view_if_needed()
        page.wait_for_function(
            "document.querySelector('#reservar').classList.contains('is-visible')")
    finally:
        page.close()
