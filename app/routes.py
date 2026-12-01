"""All routes for the Lucila Olhasso site."""

from urllib.parse import quote

from flask import Flask, Response, jsonify, render_template, send_from_directory

#: Pre-filled so every request arrives with what Lucila needs to decide on it.
WHATSAPP_MESSAGE = (
    "Hola Lucila, quisiera solicitar un turno para navegar en 2027.\n"
    "Barco: \nEslora (pies): \nFecha deseada: \nSigno: \nChipa que llevo: "
)

#: Single source for the requirements list, so the page and the tests agree.
REQUIREMENTS: list[tuple[str, str]] = [
    ("Velero de 50 pies en adelante", "Ni un pie menos."),
    ("Barco impecable",
     "Limpio de proa a popa, por dentro y por fuera: no como el Kailua."),
    ("Velas al 100%", "Nada de velas viejas, estiradas ni remendadas."),
    ("Cabos en excelente estado", "Sin deshilachados, sin nudos misteriosos, sin cocas."),
    ("Maniobras claras y sencillas", "Cada maniobra se explica antes y se ejecuta sin gritos."),
    ("Máximo 10 viradas por salida",
     "Ni una más: acá se viene a navegar, no a esforzarse de más."),
    ("Solo clubes de élite",
     "YCA o Náutico San Isidro. No voy a clubes de pobres como el Buchardo."),
    ("Signo compatible",
     "Lucila es de Cáncer. Aries, Libra, Sagitario y Acuario no embarcan."),
    ("Mucha comida a bordo", "Chipa obligatorio. Mate, y otras bebidas bien surtidas."),
]

#: The wheel as drawn, clockwise from the top, where Lucila's own sign sits.
#: "out" are the signs popular astrology sets against Cancer: its two squares
#: (Aries, Libra) and the fire and air signs opposite its temperament.
ZODIAC: list[tuple[str, str, str]] = [
    ("Cáncer", "cancer", "own"),
    ("Leo", "leo", ""),
    ("Virgo", "virgo", ""),
    ("Libra", "libra", "out"),
    ("Escorpio", "escorpio", ""),
    ("Sagitario", "sagitario", "out"),
    ("Capricornio", "capricornio", ""),
    ("Acuario", "acuario", "out"),
    ("Piscis", "piscis", ""),
    ("Aries", "aries", "out"),
    ("Tauro", "tauro", ""),
    ("Géminis", "geminis", ""),
]

_ROMAN = ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def roman(number: int) -> str:
    """Roman numeral for an article of the on-board rules."""
    numeral = ""
    for value, symbol in _ROMAN:
        while number >= value:
            numeral += symbol
            number -= value
    return numeral


def whatsapp_url(number: str) -> str:
    """wa.me link with the booking message already typed."""
    digits = "".join(ch for ch in number if ch.isdigit())
    return f"https://wa.me/{digits}?text={quote(WHATSAPP_MESSAGE)}"


def register_routes(app: Flask) -> None:
    """Attach every route to the app."""
    app.jinja_env.filters["roman"] = roman

    @app.get("/")
    def index() -> str:
        return render_template(
            "index.html",
            requirements=REQUIREMENTS,
            zodiac=ZODIAC,
            whatsapp=whatsapp_url(app.config["WHATSAPP_NUMBER"]),
        )

    @app.get("/health")
    def health() -> Response:
        return jsonify(status="ok")

    # Browsers ask for this path whatever the page declares; without the
    # route each visit would render the whole 404 page for it.
    @app.get("/favicon.ico")
    def favicon() -> Response:
        return send_from_directory(app.static_folder or "", "img/favicon.svg",
                                   mimetype="image/svg+xml")

    @app.errorhandler(404)
    def not_found(_: Exception) -> tuple[str, int]:
        return render_template("404.html"), 404
