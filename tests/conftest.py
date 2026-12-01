"""Shared fixtures: app, HTTP client, live server, Playwright.

Import note: ``tests/`` is NOT a package, so sibling modules import by bare name.
"""

from __future__ import annotations

import os
import socket
import threading
from collections.abc import Iterator
from typing import Any

import pytest
from playwright.sync_api import Browser, sync_playwright
from werkzeug.serving import make_server

WHATSAPP_NUMBER = "+54 9 11 5555-0000"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def app_instance() -> Any:
    # A fixed number keeps the rendered link, and so the screenshots, stable.
    os.environ["WHATSAPP_NUMBER"] = WHATSAPP_NUMBER
    from app import create_app

    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture()
def client(app_instance: Any) -> Iterator[Any]:
    with app_instance.test_client() as test_client:
        yield test_client


@pytest.fixture(scope="session")
def live_server(app_instance: Any) -> Iterator[str]:
    """A real HTTP server: the test client serves no assets and runs no JS."""
    port = _free_port()
    server = make_server("127.0.0.1", port, app_instance, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        thread.join(timeout=2)


@pytest.fixture(scope="session")
def browser_instance() -> Iterator[Browser]:
    # Firefox, as in Kailua: the committed baselines are rendered with it.
    with sync_playwright() as playwright:
        browser = playwright.firefox.launch()
        try:
            yield browser
        finally:
            browser.close()
