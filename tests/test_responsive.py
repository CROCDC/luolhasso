"""Every page x every viewport: no horizontal overflow, and no visual change."""

from __future__ import annotations

import pytest
from playwright.sync_api import Browser

from pages import PUBLIC_PAGES, VIEWPORTS, page_slug
from visual import check_screenshot, settle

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
    context = browser_instance.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    try:
        page.goto(live_server, wait_until="networkidle")
        page.locator("#reservar").scroll_into_view_if_needed()
        page.wait_for_function(
            "document.querySelector('#reservar').classList.contains('is-visible')")
    finally:
        context.close()


def test_picking_a_sign_turns_the_wheel_and_gives_the_verdict(
        live_server: str, browser_instance: Browser) -> None:
    context = browser_instance.new_context(viewport={"width": 1280, "height": 720})
    page = context.new_page()
    try:
        page.goto(live_server, wait_until="networkidle")
        # The chips rise into place when their section is revealed. On the Pi
        # a click aimed while they were still moving landed beside the chip,
        # so the page is brought to rest first.
        settle(page)
        # text_content, not inner_text: the title is upper-cased by the
        # stylesheet and inner_text would return it that way.
        verdict = page.locator(".verdict")
        assert "El signo de Lucila" in verdict.text_content()

        page.locator(".chip", has_text="Aries").click()
        assert "No embarca" in verdict.text_content()
        assert "is-out" in verdict.get_attribute("class")
        # Aries sits three places before Cáncer, so the ring turns a quarter.
        turn = page.locator(".astro").evaluate("node => node.style.getPropertyValue('--turn')")
        assert turn == "90deg"

        page.locator(".chip", has_text="Piscis").click()
        assert "Bienvenido a bordo" in verdict.text_content()
        assert page.locator(".chip[aria-pressed=true]").text_content().strip() == "Piscis"
    finally:
        context.close()


def test_left_alone_the_wheel_wanders_until_a_sign_is_picked(
        live_server: str, browser_instance: Browser) -> None:
    context = browser_instance.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        # The page's clock is ours, so fifteen seconds cost nothing and the
        # test does not depend on how fast the machine is.
        page.clock.install()
        page.goto(live_server, wait_until="networkidle")
        settle(page)
        name = page.locator(".verdict-name b")
        astro = page.locator(".astro")
        astro.scroll_into_view_if_needed()
        page.wait_for_function("document.querySelector('.astro').dataset.auto === 'armed'")
        assert name.text_content() == "Cáncer"

        page.clock.fast_forward(14000)
        assert name.text_content() == "Cáncer"
        page.clock.fast_forward(1500)
        first = name.text_content()
        assert first != "Cáncer"
        assert astro.get_attribute("data-auto") == "on"
        page.clock.fast_forward(4000)
        second = name.text_content()
        assert second != first

        page.locator(".chip", has_text="Tauro").click()
        assert astro.get_attribute("data-auto") == "off"
        page.clock.fast_forward(60000)
        assert name.text_content() == "Tauro"
    finally:
        context.close()
