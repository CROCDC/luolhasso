"""Every route, happy and error paths, through the test client."""

from __future__ import annotations

import pathlib
import re
from typing import Any
from urllib.parse import parse_qs, urlparse

from flask import url_for

from app.routes import (NEW_REQUIREMENTS, REQUIREMENTS, TALLY, TRAJECTORY, VERDICTS,
                        WHATSAPP_MESSAGE, ZODIAC, roman, whatsapp_url)


def test_home_renders_every_requirement(client: Any) -> None:
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for title, detail in REQUIREMENTS:
        assert title in html
        assert detail in html


def test_the_cats_waiting_at_home_have_their_chips(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    rulebook = html[html.index("Nuevos requisitos"):html.index('class="rules-foot"')]
    crew = NEW_REQUIREMENTS[-1][2]
    assert [name for name, _, _ in crew] == ["Brazu", "Charly"]
    assert "En casa la esperan" in rulebook
    for name, photo, caption in crew:
        assert f"<b>{name}</b>" in rulebook
        assert f"<small>{caption}</small>" in rulebook
        assert f'src="/static/{photo}?v=' in rulebook
        assert client.get(f"/static/{photo}").mimetype == "image/webp"


def test_new_requirements_follow_under_their_own_heading(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    heading = html.index("Nuevos requisitos")
    assert html.index(REQUIREMENTS[-1][0]) < heading
    first = len(REQUIREMENTS) + 1
    assert f'<ol start="{first}">' in html
    # The marquee above names them too, so only the rulebook after the
    # heading counts.
    rulebook = html[heading:]
    for offset, (title, detail, _) in enumerate(NEW_REQUIREMENTS):
        assert title in rulebook
        assert detail in rulebook
        assert f"<span>{roman(first + offset)}</span>" in html
    assert html.count('class="badge-new"') == len(NEW_REQUIREMENTS)


def test_the_logbook_tells_her_trajectory_in_order(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    logbook = html[html.index('id="trayectoria"'):html.index('id="carta-astral"')]
    places = [logbook.index(leg.title) for leg in TRAJECTORY]
    assert places == sorted(places)
    for leg in TRAJECTORY:
        for field in (leg.when, leg.where, leg.role, leg.text, leg.distance):
            assert field in logbook
    for figure, label in TALLY:
        assert f"<dt>{figure}</dt><dd>{label}</dd>" in logbook
    assert logbook.count("is-ahead") == 1 and "En preparación" in logbook
    for name in ("Bob Pérez Patiño", "Pablo Hernán Furchi", "Duende Chino Náutico",
                 "Fórmula PRFV 2026", "16 de mayo de 2026", "Mar del Plata", "2028"):
        assert name in logbook
    assert 'href="#trayectoria"' in html
    assert "se disfruta con facturas y mucho, mucho mate." in TRAJECTORY[1].text
    titles = [leg.title for leg in TRAJECTORY]
    assert titles.index("Campeona") < titles.index("Ida y vuelta a Riachuelo") \
        < titles.index("Curso de regatas")
    by_title = {leg.title: leg for leg in TRAJECTORY}
    assert "Riachuelo (Uruguay)" in by_title["Ida y vuelta a Riachuelo"].where
    assert by_title["Ida y vuelta a Riachuelo"].distance == "Unas 65 millas, ida y vuelta"
    assert by_title["Travesía a Mar del Plata"].distance == "Unas 255 millas"
    assert '<p class="log-miles">Unas 255 millas</p>' in logbook
    assert "as de guía" in by_title["Travesía a Mar del Plata"].text
    assert by_title["Ida y vuelta a Riachuelo"].role.startswith("Timonel")
    assert by_title["Ida y vuelta a Riachuelo"].role.endswith("(con mal timing)")
    assert "iba al timón" in by_title["Ida y vuelta a Riachuelo"].text
    assert "La Boca" not in by_title["Ida y vuelta a Riachuelo"].text
    assert ("Se dice que el premio todavía tiene migajas de chipa y algún que otro palito "
            "de yerba (fuente: "
            '<a class="log-source" href="https://elpampero.com.ar" target="_blank" '
            'rel="noopener">El Pampero</a>).') in logbook
    assert [label for _, label in TALLY][0] == "millas de travesía, más o menos"
    assert "mejores de su generación" not in logbook[logbook.index("log-tally"):]
    voyage = TRAJECTORY[-1]
    assert voyage.role == "Capitana"
    assert "hora y media" not in voyage.text


def test_home_states_what_makes_it_exclusive(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    assert "a partir de 2027" in html
    assert "Chipa obligatorio" in html
    assert "no como el Kailua" in html
    assert "50 pies" in html
    assert "10 viradas" in html
    assert "clubes de élite" in html
    assert "Aclaración necesaria" not in html


def test_home_shows_her_sign_and_names_every_excluded_one(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    assert "6 de julio" in html
    assert [sign.name for sign in ZODIAC if sign.status == "own"] == ["Cáncer"]
    rule = dict(REQUIREMENTS)["Signo compatible"]
    excluded = [sign.name for sign in ZODIAC if sign.status == "out"]
    assert len(excluded) == 4
    for name in excluded:
        assert name in rule
    for sign in ZODIAC:
        assert sign.name in html
        assert sign.dates in html
        assert sign.line in html
    assert set(VERDICTS) == {sign.status for sign in ZODIAC}


def test_home_links_to_the_configured_whatsapp(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    assert "https://wa.me/5491155550000?text=" in html


def test_health_names_the_commit_and_is_never_cached(client: Any, app_instance: Any) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "commit": app_instance.config["GIT_SHA"]}
    assert response.headers["Cache-Control"] == "no-store"


def test_commit_comes_from_the_image(monkeypatch: Any) -> None:
    from app.factory import create_app

    monkeypatch.setenv("GIT_SHA", "abc123")
    assert create_app().config["GIT_SHA"] == "abc123"
    monkeypatch.delenv("GIT_SHA")
    assert create_app().config["GIT_SHA"] == "unknown"


def test_fonts_are_served_as_fonts(client: Any) -> None:
    response = client.get("/static/fonts/jost-latin-300-normal.woff2")
    assert response.mimetype == "font/woff2"


def test_nothing_a_visitor_can_read_carries_a_comment() -> None:
    served = pathlib.Path(__file__).parent.parent / "app"
    for path in [*served.glob("templates/*.html"), *served.glob("static/css/*.css"),
                 *served.glob("static/js/*.js"), *served.glob("static/img/*.svg")]:
        text = path.read_text(encoding="utf-8")
        assert "<!--" not in text and "/*" not in text, path.name
        if path.suffix == ".js":
            assert not [line for line in text.splitlines() if line.strip().startswith("//")]


def test_link_preview_is_absolute_and_its_image_exists(client: Any, app_instance: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    site = app_instance.config["SITE_URL"]
    assert site.startswith("https://")
    image = re.search(r'<meta property="og:image" content="([^"]+)"', html).group(1)
    assert image.startswith(f"{site}/static/img/og.jpg")
    assert f'<meta property="og:url" content="{site}/">' in html
    assert f'<link rel="canonical" href="{site}/">' in html
    response = client.get(image.removeprefix(site))
    assert response.status_code == 200
    assert response.mimetype == "image/jpeg"


def test_link_preview_carries_what_whatsapp_and_twitter_read(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    for tag in ('property="og:site_name"', 'property="og:image:secure_url"',
                'property="og:image:type" content="image/jpeg"',
                'name="twitter:card" content="summary_large_image"',
                'name="twitter:image"', 'name="twitter:title"'):
        assert tag in html, tag


def test_every_page_credits_next_tech(client: Any) -> None:
    for path in ("/", "/no-existe"):
        html = client.get(path).get_data(as_text=True)
        assert "<nexttech-footer></nexttech-footer>" in html
        assert 'src="https://nexttech.com.ar/static/js/nexttechFooter.js" defer' in html


def test_every_response_carries_the_hardening_headers(client: Any) -> None:
    for path in ("/", "/health", "/no-existe", "/static/css/style.css"):
        headers = client.get(path).headers
        assert headers["X-Content-Type-Options"] == "nosniff"
        assert headers["X-Frame-Options"] == "DENY"
        assert headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_no_search_engine_is_allowed_to_list_the_site(client: Any) -> None:
    directives = "noindex, nofollow, noarchive, noimageindex"
    for path in ("/", "/health", "/no-existe", "/static/img/og.jpg", "/favicon.ico"):
        assert client.get(path).headers["X-Robots-Tag"] == directives, path
    for path in ("/", "/no-existe"):
        html = client.get(path).get_data(as_text=True)
        assert f'<meta name="robots" content="{directives}">' in html


def test_favicon_is_the_svg_mark(client: Any) -> None:
    response = client.get("/favicon.ico")
    assert response.status_code == 200
    assert response.mimetype == "image/svg+xml"
    assert b"<svg" in response.get_data()


def test_unknown_path_is_a_styled_404(client: Any) -> None:
    response = client.get("/no-existe")
    assert response.status_code == 404
    assert "Fuera de rumbo" in response.get_data(as_text=True)


def test_static_assets_are_served(client: Any) -> None:
    for path in ("/static/css/style.css", "/static/js/main.js"):
        assert client.get(path).status_code == 200


def test_every_photo_the_page_names_is_there(client: Any) -> None:
    html = client.get("/").get_data(as_text=True)
    photos = set(re.findall(r"/static/img/[\w.-]+\.webp\?v=\w+", html))
    assert len(photos) == 6
    for url in photos:
        response = client.get(url)
        assert response.status_code == 200
        assert response.mimetype == "image/webp"
    assert "Foto:" not in html and "Fondo:" not in html


def test_whatsapp_url_keeps_only_digits_and_the_message() -> None:
    url = urlparse(whatsapp_url("+54 (9) 11-1234"))
    assert url.netloc == "wa.me"
    assert url.path == "/549111234"
    assert parse_qs(url.query)["text"] == [WHATSAPP_MESSAGE]


def test_default_number_when_env_is_unset(monkeypatch: Any) -> None:
    monkeypatch.delenv("WHATSAPP_NUMBER", raising=False)
    from app.factory import _DEFAULT_WHATSAPP, create_app

    assert create_app().config["WHATSAPP_NUMBER"] == _DEFAULT_WHATSAPP


def test_articles_are_numbered_in_roman() -> None:
    assert [roman(n) for n in (1, 4, 7, 9, 14)] == ["I", "IV", "VII", "IX", "XIV"]


def test_only_existing_static_files_get_a_version(app_instance: Any) -> None:
    with app_instance.test_request_context():
        assert "?v=" in url_for("static", filename="css/style.css")
        assert "?v=" not in url_for("static", filename="css/missing.css")
        font = "fonts/jost-latin-300-normal.woff2"
        assert url_for("static", filename=font) == f"/static/{font}"
        assert url_for("health") == "/health"
