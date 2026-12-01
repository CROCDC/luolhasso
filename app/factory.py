"""Flask application factory for Lucila Olhasso."""

import os

from dotenv import load_dotenv
from flask import Flask
from flask_compress import Compress
from werkzeug.middleware.proxy_fix import ProxyFix

from app.routes import register_routes

load_dotenv()

compress: Compress = Compress()

_STATIC_CACHE_MAX_AGE = 60 * 60 * 24 * 365

# Placeholder until the owner hands over the real number; the env var wins.
_DEFAULT_WHATSAPP = "5490000000000"


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # Behind nginx-proxy (one hop), same as Kailua on the Pi.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    app.config["WHATSAPP_NUMBER"] = os.getenv("WHATSAPP_NUMBER", _DEFAULT_WHATSAPP)
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = _STATIC_CACHE_MAX_AGE

    compress.init_app(app)
    register_routes(app)
    return app
