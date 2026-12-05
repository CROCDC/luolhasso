"""Flask application factory for Lucila Olhasso."""

import hashlib
import mimetypes
import os
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from flask import Flask, Response
from flask_compress import Compress
from werkzeug.middleware.proxy_fix import ProxyFix

from app.routes import register_routes

load_dotenv()

compress: Compress = Compress()

_STATIC_CACHE_MAX_AGE = 60 * 60 * 24 * 365

# python:3.12-slim ships no mime.types, so without these the fonts and the
# photos go out as application/octet-stream.
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("image/webp", ".webp")

# The env var wins, so the number can change without a release.
_DEFAULT_WHATSAPP = "5491123831707"


@lru_cache(maxsize=None)
def _asset_version(path: str) -> str | None:
    """Short content hash of a static file, or None when it does not exist."""
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()[:10]


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # Behind nginx-proxy (one hop), same as Kailua on the Pi.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    app.config["WHATSAPP_NUMBER"] = os.getenv("WHATSAPP_NUMBER", _DEFAULT_WHATSAPP)
    # Baked into the image by the pipeline; the Deploy workflow reads it back
    # from /health to know which commit production is serving.
    app.config["GIT_SHA"] = os.getenv("GIT_SHA", "unknown")
    # A link preview is fetched by WhatsApp's servers, which need absolute
    # URLs; taken from here rather than from the request, whose host and
    # scheme depend on what each proxy in front chose to forward.
    app.config["SITE_URL"] = os.getenv("SITE_URL", "https://lucilaolhasso.com.ar").rstrip("/")
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = _STATIC_CACHE_MAX_AGE

    # Static files are cached for a year, so their URLs carry a content hash:
    # without it a returning visitor keeps the stylesheet of the last deploy.
    @app.url_defaults
    def version_static(endpoint: str, values: dict[str, Any]) -> None:
        if endpoint != "static" or "filename" not in values:
            return
        # The stylesheet names the fonts by their bare path, so a versioned
        # preload would be a second URL and the browser would fetch each twice.
        if values["filename"].startswith("fonts/"):
            return
        version = _asset_version(os.path.join(app.static_folder or "", values["filename"]))
        if version:
            values["v"] = version

    @app.context_processor
    def site() -> dict[str, str]:
        return {"site_url": app.config["SITE_URL"]}

    @app.after_request
    def harden(response: Response) -> Response:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        # The site is a joke among friends and must not come up when someone
        # searches her name. A header rather than robots.txt: a crawler barred
        # from a page never reads its noindex and may list the bare URL anyway,
        # and the header also reaches the photos, which carry no meta tags.
        response.headers.setdefault("X-Robots-Tag", "noindex, nofollow, noarchive, noimageindex")
        return response

    compress.init_app(app)
    register_routes(app)
    return app
