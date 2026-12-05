"""All routes for the Lucila Olhasso site."""

from typing import NamedTuple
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
    ("Mucha comida a bordo", "Chipa obligatorio. Mate y otras bebidas, bien surtidas."),
]

#: Added after the rulebook was first published; the page shows them under
#: their own heading and keeps counting from where the first list stops.
NEW_REQUIREMENTS: list[tuple[str, str, list[tuple[str, str, str]]]] = [
    # A non-breaking hyphen: a narrow phone otherwise wraps the title as
    # "self-" / "tailing".
    ("Molinetes con self\u2011tailing",
     "El nudo de cornamusa es difícil, y la náutica no es para renegar.", []),
    ("Salidas de hora y media",
     "Ni un minuto más: en casa la esperan Brazu, Charly, un capítulo de Los Simpson "
     "y su pijama.",
     # The cats who wait at home, each photo cropped to the face.
     [("Brazu", "img/gato-brazu.webp", "Supervisa la compu"),
      ("Charly", "img/gato-charly.webp", "Custodia el sillón")]),
]


class Sign(NamedTuple):
    """One sign on the wheel and what Lucila makes of it."""

    name: str
    slug: str
    status: str
    dates: str
    line: str


#: The wheel as drawn, clockwise from the top, where Lucila's own sign sits.
#: "out" are the signs popular astrology sets against Cancer: its two squares
#: (Aries, Libra) and the fire and air signs opposite its temperament.
ZODIAC: list[Sign] = [
    Sign("Cáncer", "cancer", "own", "21 jun – 22 jul",
         "Signo de agua, como ella. Trato preferencial."),
    Sign("Leo", "leo", "", "23 jul – 22 ago", "Puede posar en proa, mientras no tape la vela."),
    Sign("Virgo", "virgo", "", "23 ago – 22 sep", "Aduja los cabos sin que nadie se lo pida."),
    Sign("Libra", "libra", "out", "23 sep – 22 oct", "Todavía está decidiendo si viene."),
    Sign("Escorpio", "escorpio", "", "23 oct – 21 nov", "Signo de agua: es de la casa."),
    Sign("Sagitario", "sagitario", "out", "22 nov – 21 dic", "Promete mucho y trae poca chipa."),
    Sign("Capricornio", "capricornio", "", "22 dic – 19 ene", "Llega puntual a la amarra."),
    Sign("Acuario", "acuario", "out", "20 ene – 18 feb", "Querría rediseñar la maniobra."),
    Sign("Piscis", "piscis", "", "19 feb – 20 mar", "Signo de agua: nada que explicar."),
    Sign("Aries", "aries", "out", "21 mar – 19 abr", "Demasiado apuro para solo diez viradas."),
    Sign("Tauro", "tauro", "", "20 abr – 20 may", "Entiende de comida a bordo."),
    Sign("Géminis", "geminis", "", "21 may – 20 jun", "Conversa por dos y ceba mate."),
]

#: What the checker announces for each status.
VERDICTS: dict[str, str] = {
    "own": "El signo de Lucila",
    "out": "No embarca",
    "": "Bienvenido a bordo",
}


class Leg(NamedTuple):
    """One entry of the logbook, oldest first."""

    when: str
    where: str
    title: str
    role: str
    text: str
    ahead: bool = False
    distance: str = ""
    #: (name, url) of where a claim in the text comes from; shown as a link.
    source: tuple[str, str] | None = None


#: Where a date is unknown the logbook says why instead of inventing one.
TRAJECTORY: list[Leg] = [
    Leg("2022", "YCO", "Curso de timonel", "Alumna aplicada",
        "Aprende a gobernar con Bob Pérez Patiño, el mejor instructor de su generación. "
        "Primera lección: la caña se mueve para el otro lado. Segunda: el mate no se "
        "apoya en la bañera."),
    Leg("Fecha borrada por una ola", "Río de la Plata", "Salidas con Pablo Hernán Furchi",
        "Tripulante con criterio",
        "Arquitecto naval, ex pelado y, otra vez, el mejor de su generación: Lucila no "
        "navega con cualquiera. Aprende que un barco se diseña con regla y calculadora, "
        "y se disfruta con facturas y mucho, mucho mate."),
    Leg("Fecha: entre mate y mate", "San Isidro → Mar del Plata", "Travesía a Mar del Plata",
        "Co-capitana · Administración de alimentos y su consumo correspondiente",
        "El cargo oficial era administrar los alimentos; el extraoficial, consumirlos. "
        "Cumplió los dos. El barco llegó entero, la tripulación feliz y la despensa vacía, "
        "tal como estaba planificado. Y todo sin saber hacer un as de guía: los cabos los "
        "amarraba otro; ella amarraba la despensa.",
        distance="Unas 255 millas"),
    Leg("16 de mayo de 2026", "Fórmula PRFV 2026", "Campeona", "Co-capitana y proa",
        "Co-capitana y proa a la vez: desde adelante se ve todo primero, incluida la "
        "línea de llegada. La cruzó campeona. Se dice que el premio todavía tiene migajas "
        "de chipa y algún que otro palito de yerba",
        source=("El Pampero", "https://elpampero.com.ar")),
    Leg("2026", "San Isidro → Riachuelo (Uruguay) → San Isidro", "Ida y vuelta a Riachuelo",
        "Timonel · Responsable de gritar «¡botavara!» (con mal timing)",
        "Ella iba al timón y descubrió que las trasluchadas no son su fuerte: la botavara "
        "pasó de banda sin aviso, la tripulación se agachó justo y el mate no se volcó. "
        "Prioridades claras. Desde entonces, a favor del viento, prefiere virar por avante "
        "y dar la vuelta larga.",
        distance="Unas 65 millas, ida y vuelta"),
    Leg("2026", "Escuela del Duende Chino Náutico", "Curso de regatas", "Alumna avanzada",
        "Nadie conoce su nombre real. Aparece en el muelle, explica la largada perfecta y "
        "se esfuma antes de que alguien le ofrezca chipa. Lucila anotó todo."),
    Leg("2028", "Alrededor del mundo", "Primera vuelta al mundo en solitario", "Capitana",
        "Ya está comprando la comida y el chipa. Todavía no tiene el barco. Requisitos del "
        "barco: 50 pies o más y molinetes self\u2011tailing. Las escalas, donde haya buen "
        "chipa.",
        ahead=True),
]

#: The logbook's numbers, in the same spirit.
TALLY: list[tuple[str, str]] = [
    # Mar del Plata (about 255) plus Riachuelo and back (about 65).
    ("320", "millas de travesía, más o menos"),
    ("1", "campeonato desde la proa"),
    ("0", "barcos para la vuelta al mundo"),
    ("∞", "chipas en la despensa"),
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
            new_requirements=NEW_REQUIREMENTS,
            zodiac=ZODIAC,
            verdicts=VERDICTS,
            trajectory=TRAJECTORY,
            tally=TALLY,
            whatsapp=whatsapp_url(app.config["WHATSAPP_NUMBER"]),
        )

    @app.get("/health")
    def health() -> Response:
        response = jsonify(status="ok", commit=app.config["GIT_SHA"])
        # The Deploy workflow polls this through Cloudflare: a cached answer
        # would name the previous commit for as long as it lived.
        response.headers["Cache-Control"] = "no-store"
        return response

    # Browsers ask for this path whatever the page declares; without the
    # route each visit would render the whole 404 page for it.
    @app.get("/favicon.ico")
    def favicon() -> Response:
        return send_from_directory(app.static_folder or "", "img/favicon.svg",
                                   mimetype="image/svg+xml")

    @app.errorhandler(404)
    def not_found(_: Exception) -> tuple[str, int]:
        return render_template("404.html"), 404
