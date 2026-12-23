"""Build the static, read-only demo of Gloz into demo/dist (published to GitHub Pages)."""

from __future__ import annotations

import json
import shutil
import sys
from dataclasses import asdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "demo" / "src"
sys.path.insert(0, str(ROOT))

from app import listings as catalogue  # noqa: E402
from demo.demo_data import EXTRAS, KINDS, RENT, TITLES  # noqa: E402
from demo.rental_data import OWNER_UNITS, RENTALS  # noqa: E402

CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
    "font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
)
ZONES = {
    "Waterloo": ["Zona Norte", "Zona Centro", "Zona Universidad"],
    "Kitchener": ["Zona Centro", "Zona Estación", "Zona Sur"],
    "Guelph": ["Zona Río", "Zona Molino", "Zona Parque"],
    "Toronto": ["Zona Lago", "Zona Oeste", "Zona Financiera"],
}
NOTICE = "Demo con departamentos ficticios. Sin cuentas, sin pagos, ningún dato se envía a ningún servidor."


def page(name: str, title: str, body: str) -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if href == name else ""}>{label}</a>'
        for href, label in (("index.html", "Depas"), ("index.html#publicar", "Publicar depa"), ("index.html#comparar", "Comparar"), ("agents.html", "Para agentes"))
    )
    kind = {"index.html": "browse", "home.html": "detail", "compare.html": "compare", "agents.html": "agents"}[name]
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="no-referrer">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Demo de renta de departamentos ficticios en Waterloo, Kitchener, Guelph y Toronto.">
  <title>{title} | Gloz demo</title>
  <link rel="icon" href="img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="css/gloz.css">
  <link rel="stylesheet" href="css/demo.css">
  <link rel="stylesheet" href="css/rental.css">
  <script src="js/guard.js"></script>
  <script src="js/data.js" defer></script>
  <script src="js/logic.js" defer></script>
  <script src="js/rental.js" defer></script>
  <script src="js/app.js" defer></script>
  <script src="js/owner.js" defer></script>
</head>
<body data-page="{kind}">
  <a class="skip-link" href="#main">Saltar al contenido</a>
  <header class="site-header"><div class="shell header-row">
    <a class="brand" href="index.html"><span class="brand-word">Gloz</span></a>
    <nav class="demo-nav" aria-label="Principal">{nav}<a href="https://github.com/Hsoja/Gloz" target="_blank" rel="noopener noreferrer">Código</a></nav>
  </div></header>
  <main id="main" class="shell demo-main">
<noscript><p>Esta demo necesita JavaScript.</p></noscript>
<p id="live" class="live" role="status"></p>
{body}
  </main>
  <footer class="site-footer"><div class="shell">
    <p>{NOTICE}</p>
    <p class="footer-small">Proyecto de portafolio: ningún depa está disponible en la vida real. Tus favoritos son solo identificadores ficticios guardados en este navegador. El proveedor que aloja el sitio puede registrar direcciones IP.</p>
  </div></footer>
</body>
</html>
"""


def options(pairs) -> str:
    return "".join(f'<option value="{escape(v)}">{escape(label)}</option>' for v, label in pairs)


def select(name: str, label: str, inner: str) -> str:
    return f'<div class="field"><label for="f-{name}">{label}</label><select id="f-{name}" name="{name}">{inner}</select></div>'


def field(name: str, label: str, attrs: str) -> str:
    return f'<div class="field"><label for="f-{name}">{label}</label><input id="f-{name}" name="{name}" {attrs}></div>'


def chip(kind: str, name: str, value: str, label: str, checked: bool = False) -> str:
    on = " checked" if checked else ""
    return f'<label class="chip"><input type="{kind}" name="{name}" value="{value}"{on}><span>{label}</span></label>'


def chips(legend: str, name: str, choices) -> str:
    inner = chip("radio", name, "", "Todas" if name == "kind" else "Cualquiera", True)
    inner += "".join(chip("radio", name, value, label) for value, label in choices)
    return f'<fieldset class="chips"><legend>{legend}</legend>{inner}</fieldset>'


def slider(name: str, label: str, value: int) -> str:
    return (f'<div class="field"><label for="{name}Slider">{label} <output id="{name}Label" for="{name}Slider"></output></label>'
            f'<input id="{name}Slider" type="range" min="0" max="100" step="1" value="{value}"></div>')


def browse_page() -> str:
    hero = (
        '<section class="hero-simple"><h1 class="display">Rentar sin sorpresas.</h1>'
        '<p class="lede">Demo para buscar depas ficticios en Waterloo, Kitchener, Guelph y Toronto.</p></section>'
    )
    bar = (
        '<div class="search-bar">'
        + field("q", "¿Dónde? (barrio o nombre)", 'type="search" maxlength="60" placeholder="Uptown, King West…" autocomplete="off"')
        + select("city", "Ciudad", options([("", "Cualquiera")] + [(c, c) for c in catalogue.CITIES]))
        + field("maxPrice", "Renta máxima al mes", 'type="number" inputmode="numeric" min="1" max="20000000" placeholder="Sin límite"')
        + '<button class="btn btn-primary" type="submit">Buscar</button></div>'
    )
    sheet = (
        '<button id="open-filters" type="button" class="btn btn-outline btn-block" aria-expanded="false" aria-controls="sheet">Filtros</button>'
        '<div id="sheet" class="sheet" role="group" aria-label="Filtros">'
        '<div class="sheet-head"><h2 class="title-sm">Filtros</h2><button id="close-filters" type="button" class="btn btn-quiet">Cerrar</button></div>'
        + chips("Recámaras", "beds", [(n, f"{n}+") for n in "1234"])
        + chips("Baños", "baths", [(n, f"{n}+") for n in "123"])
        + chips("Tipo de vivienda", "kind", [(k, KINDS[k]) for k in catalogue.KINDS])
        + '<fieldset class="chips"><legend>Extras</legend>'
        + chip("checkbox", "furnished", "1", "Amueblado") + chip("checkbox", "pets", "1", "Mascotas")
        + chip("checkbox", "parking", "1", "Estacionamiento") + "</fieldset>"
        + '<fieldset class="sliders"><legend>Rango de renta</legend>' + slider("min", "Mínimo:", 0) + slider("max", "Máximo:", 100) + "</fieldset>"
        + select("sort", "Ordenar", options((("", "Destacadas"), ("price_asc", "Renta: menor a mayor"), ("price_desc", "Renta: mayor a menor"))))
        + '<div class="sheet-actions"><button id="clear-filters" type="button" class="btn btn-quiet">Limpiar filtros</button>'
        '<button id="apply-filters" type="button" class="btn btn-primary">Ver depas</button></div></div>'
    )
    empty = (
        '<div id="empty" class="empty" hidden><svg viewBox="0 0 160 120" aria-hidden="true" class="empty-art">'
        '<path d="M20 60 80 15l60 45M35 52v55h90V52M68 107V75h24v32"/><circle cx="122" cy="30" r="14"/><path d="m132 40 14 14"/></svg>'
        '<h2 class="title-sm">No encontramos depas así</h2><p>Prueba con una renta más alta, menos recámaras u otra ciudad.</p>'
        '<button id="clear-empty" type="button" class="btn btn-primary">Limpiar filtros</button></div>'
    )
    results = (
        '<div id="results-head" class="results-head"><h2 class="title"><span id="count" role="status"></span></h2></div>'
        '<div class="explore"><div><div id="results" class="card-grid"></div>' + empty + "</div>"
        '<aside class="map-box" aria-labelledby="map-title"><h2 id="map-title" class="title-sm">Mapa ilustrativo</h2>'
        '<svg id="map" viewBox="0 0 600 360" role="group" aria-label="Mapa ilustrativo con los depas"></svg>'
        '<p class="fine-print">No es un mapa real: ubicaciones y distancias son inventadas. Toca un pin para resaltar el depa.</p></aside></div>'
        '<div id="tray" class="tray" hidden><span id="tray-text"></span><a class="btn btn-light btn-small" href="#comparar">Ver comparación</a></div>'
    )
    search = ('<form id="filters" class="finder" aria-label="Buscar depas"><span id="explorar" class="anchor"></span>'
              + bar + sheet + "</form>" + '<div id="active-filters" class="active-filters" aria-label="Filtros activos"></div>'
              + results + compare_section("h2"))
    modes = (
        '<div class="modes" role="group" aria-label="¿Qué quieres hacer?">'
        '<button type="button" id="mode-search" class="mode" aria-pressed="true" aria-controls="view-search">Busco rentar</button>'
        '<button type="button" id="mode-owner" class="mode" aria-pressed="false" aria-controls="view-owner">Quiero rentar mi depa</button></div>'
    )
    return (hero + modes + f'<div id="view-search">{search}</div><div id="view-owner" hidden>{owner_view()}</div>'
            + how_section() + scam_section() + idea_section())


def step(title: str, body: str) -> str:
    return f'<div data-step><h2 class="title-sm" tabindex="-1">{title}</h2><div class="step-fields">{body}</div></div>'


def toggle(name: str, value: str, label: str, checked: bool = False) -> str:
    return chip("checkbox", name, value, label, checked)


def plain_select(name: str, label: str, values) -> str:
    return select(name, label, options([(v, v) for v in values]))


def owner_view() -> str:
    labels = ("Datos básicos", "Renta", "Servicios", "Reglas", "Vista previa")
    progress = "".join(f"<li>{n}</li>" for n in labels)
    steps = (
        step("1. Datos básicos",
             plain_select("city", "Ciudad", catalogue.CITIES) + select("zone", "Zona general", "")
             + select("kind", "Tipo", options([(k, KINDS[k]) for k in ("Condo", "Loft", "Studio", "Townhouse", "House")]))
             + select("beds", "Recámaras", options([(str(n), str(n)) for n in (1, 0, 2, 3, 4)]))
             + plain_select("baths", "Baños", ("1", "1.5", "2", "3"))
             + field("sqm", "Superficie (m²)", 'type="number" min="15" max="500" value="60"')
             + '<div class="step-chips">' + toggle("furnished", "1", "Amueblado") + toggle("pets", "1", "Acepto mascotas") + "</div>")
        + step("2. Renta",
               field("rent", "Renta mensual de ejemplo (opcional)", 'type="number" min="300" max="20000" placeholder="Usar la sugerida"')
               + plain_select("term", "Plazo mínimo (meses)", ("12", "6", "24"))
               + '<p id="suggest-hint" class="fine-print"></p>')
        + step("3. Servicios", '<fieldset class="chips"><legend>Incluidos en la renta</legend>'
               + "".join(toggle("service", v, v.capitalize()) for v in ("agua", "calefacción", "luz", "internet", "lavandería", "estacionamiento"))
               + "</fieldset>")
        + step("4. Reglas",
               plain_select("smoking", "Fumar", ("prohibido", "solo afuera"))
               + plain_select("visits", "Visitas", ("permitidas", "hasta las 11 pm", "con aviso previo"))
               + plain_select("quiet", "Silencio", ("de 10 pm a 7 am", "de 11 pm a 8 am")))
        + step("5. Vista previa", '<div id="preview" class="preview"></div><h3 class="title-sm">Cuentas del dueño</h3>'
               '<dl id="estimate" class="estimate"></dl><p class="notice">Estimación de ejemplo, no es asesoría financiera.</p>')
    )
    html = (
        '<section class="section-flush" aria-labelledby="sim-title"><h1 id="sim-title" class="title-lg">Publica tu depa (simulado)</h1>'
        '<p class="notice">No pongas datos reales, es una demo y nada se guarda ni se publica.</p>'
        f'<ol id="progress" class="progress">{progress}</ol>'
        f'<form id="wizard" class="panel wizard" autocomplete="off" novalidate>{steps}'
        '<p id="wizard-error" class="field-error" role="alert"></p><div class="wizard-actions">'
        '<button id="back" type="button" class="btn btn-outline">Atrás</button>'
        '<button id="next" type="submit" class="btn btn-primary">Siguiente</button>'
        '<button id="restart" type="button" class="btn btn-quiet">Reiniciar y borrar</button></div></form></section>'
        '<section class="section-flush" aria-labelledby="panel-title"><h2 id="panel-title" class="title">Mis depas</h2>'
        '<p class="tag-demo">Panel de demostración: depas, estados y cifras son inventados.</p>'
        '<p id="owner-live" class="fine-print" role="status"></p><div id="owner-units" class="owner-grid"></div></section>'
    )
    # The search form on the same page already uses the f- ids.
    return html.replace('id="f-', 'id="w-').replace('for="f-', 'for="w-')


def scam_section() -> str:
    tips = (
        ("Ve el depa antes de depositar", "No mandes dinero por un lugar que no has visto en persona o en un recorrido en vivo."),
        ("Duda de la ganga", "Un precio muy por debajo de la zona merece preguntas y comparar con otros anuncios."),
        ("Contrato primero, pago después", "Lee el contrato completo y guarda un comprobante de cada pago."),
        ("Confirma quién renta", "Pide que demuestre que es el dueño o que tiene permiso para rentarlo."),
        ("Cuida tus documentos", "Nunca mandes identificaciones ni datos bancarios por chat."),
    )
    items = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in tips)
    return ('<section id="estafas" class="section-flush safe" aria-labelledby="safe-title"><h2 id="safe-title" class="title">Renta sin caer en estafas</h2>'
            f'<ul class="safe-grid">{items}</ul><p class="fine-print">Consejos generales para informarte; no son asesoría legal.</p></section>')


def idea_section() -> str:
    def column(title, items):
        return f'<div><h3 class="title-sm">{title}</h3><ol class="how-steps">' + "".join(f"<li><p>{i}</p></li>" for i in items) + "</ol></div>"
    return ('<section id="idea" class="section-flush" aria-labelledby="how"><h2 id="how" class="title">Cómo funcionaría Gloz</h2><div class="two-sides">'
            + column("Si buscas", ("Filtras por zona, precio y lo que necesitas.", "Revisas el costo total al mes y las reglas.",
                                   "Comparas hasta 3 y eliges cuáles visitar."))
            + column("Si pones en renta", ("Describes tu depa paso a paso.", "Revisas la renta sugerida y tus cuentas.",
                                           "Sigues el interés desde tu panel."))
            + '</div><div class="notice limits"><h3 class="title-sm">Límites actuales</h3><p>Hoy es una demo. Una versión real necesitaría verificación de identidad, '
            'contratos, pagos seguros con proveedores especializados y cumplimiento legal. Nada de eso está activo aquí.</p></div>'
            f'<p class="fine-print">{NOTICE} Tus favoritos son identificadores ficticios guardados solo en tu navegador.</p></section>')


# Response headers for hosts that read a _headers file (Cloudflare Pages). GitHub Pages ignores it.
HEADERS = "\n".join((
    "/*",
    f"  Content-Security-Policy: {CSP}; frame-ancestors 'none'",
    "  X-Frame-Options: DENY",
    "  X-Content-Type-Options: nosniff",
    "  Referrer-Policy: no-referrer",
    "  Permissions-Policy: camera=(), geolocation=(), microphone=(), payment=(), usb=()",
    "  Cross-Origin-Opener-Policy: same-origin",
    "  Strict-Transport-Security: max-age=31536000",
)) + "\n"


# Without a 404.html, Cloudflare Pages answers any unknown path with the home page and status 200.
NOT_FOUND = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Página no encontrada | Gloz demo</title>
</head>
<body>
  <h1>Página no encontrada</h1>
  <p><a href="/">Ir al inicio de la demo</a></p>
</body>
</html>
"""


def compare_section(heading: str) -> str:
    return (
        f'<section id="comparar" class="section-flush" aria-labelledby="compare-title"><{heading} id="compare-title" class="title">Comparar depas</{heading}>'
        '<p class="muted">Hasta 3 depas lado a lado.</p><form id="pick" class="compare-form">'
        + select("add", "Agregar depa", "").replace('id="f-add"', 'id="add"').replace('for="f-add"', 'for="add"')
        + '<button id="clear" type="button" class="btn btn-outline">Vaciar comparador</button>'
        '<button id="clear-favorites" type="button" class="btn btn-quiet">Borrar favoritos</button></form>'
        '<div id="table-wrap" class="table-wrap" tabindex="0" role="region" aria-label="Tabla comparativa"><table id="table" class="compare"></table></div>'
        '<p id="nothing" class="notice">Tu comparador está vacío. Elige un depa arriba o usa el botón Comparar en las tarjetas.</p></section>'
    )


def how_section() -> str:
    return (
        '<section id="como" class="section-flush" aria-labelledby="how-title"><h2 id="how-title" class="title">Cómo funciona Gloz</h2><ol class="how-steps">'
        "<li><h3>Busca</h3><p>Escribe una zona o usa los filtros. Todo se filtra en tu navegador.</p></li>"
        "<li><h3>Guarda</h3><p>Marca con el corazón los depas que te gusten.</p></li>"
        "<li><h3>Compara</h3><p>Pon hasta 3 depas lado a lado, con su costo total al mes.</p></li></ol></section>"
    )


def pages() -> dict[str, str]:
    detail = (
        '<p id="missing" hidden>Ese depa no está en la demo. <a href="index.html">Ver todos los depas</a>.</p>'
        '<div id="home" hidden><a class="back-link" href="index.html#explorar">← Volver a los depas</a>'
        '<div class="detail-grid"><div><div id="photo" class="detail-media"></div><div id="thumbs" class="thumbs" role="group" aria-label="Galería"></div></div>'
        '<div class="panel"><h1 id="title" class="title-lg"></h1><p id="place" class="muted"></p><p id="price" class="price price-lg"></p>'
        '<p id="per-m2" class="per-m2"></p><p id="facts"></p><p id="published" class="fine-print"></p>'
        '<div id="actions" class="actions"></div><a class="text-link" href="index.html#comparar">Ver comparación</a></div></div>'
        '<section class="section-flush"><h2 class="title">Descripción</h2><p id="summary" class="prose"></p></section>'
        '<section class="section-flush"><h2 class="title">Características</h2><ul id="features"></ul></section>'
        '<div id="rental" hidden>'
        '<section class="section-flush" aria-labelledby="cost-title"><h2 id="cost-title" class="title">Costo total al mes</h2><form id="cost" class="compare-form" autocomplete="off">'
        + select("term", "Plazo", "".join(f'<option value="{n}"{" selected" if n == 12 else ""}>{n} meses</option>' for n in (6, 12, 24)))
        + field("income", "Ingreso mensual de ejemplo (opcional)", 'type="number" min="1" max="1000000" aria-describedby="income-note"')
        + '</form><p id="income-note" class="fine-print">El ingreso no se guarda ni se envía: se usa solo en esta pantalla y se borra al recargar.</p>'
        '<dl id="breakdown" class="breakdown"></dl><p id="total" class="price price-lg" role="status"></p><p id="share" role="status"></p>'
        '<p class="fine-print">Cifras ficticias. El depósito se reparte entre los meses del plazo para comparar; en la práctica se paga al inicio.</p></section>'
        '<section class="section-flush" aria-labelledby="sheet-title"><h2 id="sheet-title" class="title">Ficha del depa</h2><p id="terms"></p>'
        '<div class="sheet-grid"><div><h3 class="title-sm">Incluye</h3><ul id="includes"></ul></div><div><h3 class="title-sm">No incluye</h3><ul id="excludes"></ul></div>'
        '<div><h3 class="title-sm">Reglas</h3><ul id="rules"></ul></div><div><h3 class="title-sm">Requisitos de ejemplo</h3><ul id="requirements"></ul></div>'
        '<div><h3 class="title-sm">Cerca (ficticio)</h3><ul id="nearby"></ul></div></div></section>'
        '<section class="section-flush" aria-labelledby="visit-title"><h2 id="visit-title" class="title">Visita</h2>'
        '<button id="visit-open" type="button" class="btn btn-primary" aria-expanded="false" aria-controls="visit">Agendar visita</button>'
        '<form id="visit" class="panel" autocomplete="off" hidden><fieldset class="chips" id="days"><legend>Día</legend></fieldset>'
        '<fieldset class="chips" id="hours"><legend>Horario</legend></fieldset><button type="submit" class="btn btn-primary">Confirmar visita simulada</button></form>'
        '<div id="visit-done" class="notice" hidden><p id="visit-text" role="status" tabindex="-1"></p><p>No se envió ninguna solicitud real.</p>'
        '<button id="visit-cancel" type="button" class="btn btn-outline">Cancelar visita</button></div></section></div>'
        '</div>'
    )
    compare = compare_section("h1")
    plans = "".join(
        f'<section class="panel"><h2 class="title-sm">{name}</h2><p class="price">{cost}</p><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul><p class="fine-print">{note}</p></section>'
        for name, cost, items, note in (
            ("Buscador", "$0", ("Búsqueda y filtros", "Favoritos y comparador", "Calculadora de costo total"), "Funciona en esta demo."),
            ("Agente", "$39/mes", ("Hasta 15 depas", "Conteo anónimo de favoritos", "Página pública del agente"), "Planeado. Precio de ejemplo, sin validar."),
            ("Administradora", "$149/mes", ("Depas ilimitados", "Roles de equipo", "Reporte por barrio"), "Planeado. Precio de ejemplo, sin validar."),
        )
    )
    agents = (
        '<h1 class="title-lg">Gratis para quien busca. Herramientas de pago para agentes.</h1>'
        '<p class="lede">Un concepto de negocio: ningún plan de esta página se ofrece todavía.</p>'
        f'<div class="plans section-flush">{plans}</div>'
        '<section class="section-flush"><h2 class="title">Vista previa de un anuncio</h2><p class="muted">Lo que escribas se queda en esta pantalla y no se guarda.</p>'
        '<div class="settings-grid"><form id="builder" class="panel" autocomplete="off">'
        + field("title", "Título", 'type="text" maxlength="60"')
        + field("area", "Ubicación (sin dirección exacta)", 'type="text" maxlength="60"')
        + field("price", "Renta mensual", 'type="number" min="0" max="20000000"')
        + '</form><div class="panel" aria-live="polite"><p id="pv-price" class="price price-lg"></p><h3 id="pv-title" class="home-card-title"></h3><p id="pv-area" class="muted"></p></div></div></section>'
        '<section class="section-flush"><h2 class="title">Escenario de ingresos</h2><form id="scenario" class="compare-form">'
        + field("agents", "Agentes que pagan $39", 'type="number" min="0" max="10000" value="25"')
        + field("brokerages", "Administradoras que pagan $149", 'type="number" min="0" max="1000" value="3"')
        + '</form><p id="rev-month" class="price price-lg" role="status"></p><p id="rev-year" class="muted"></p>'
        '<p class="fine-print">Multiplicación simple para explorar la idea. No es un pronóstico y no hay clientes.</p></section>'
        '<section class="section-flush prose"><h2 class="title">Pasos antes de cobrar</h2><ol>'
        "<li>Entrevistar agentes locales sobre cómo miden el interés.</li>"
        "<li>Confirmar qué datos de anuncios se pueden usar legalmente.</li>"
        "<li>Revisar obligaciones de privacidad y protección al consumidor.</li>"
        "<li>Después, agregar cuentas de agente y cobro alojado.</li></ol></section>"
    )
    return {
        "index.html": page("index.html", "Depas en renta", browse_page()),
        "home.html": page("home.html", "Detalle", detail),
        "compare.html": page("compare.html", "Comparar", compare),
        "agents.html": page("agents.html", "Para agentes", agents),
    }


def demo_homes() -> list[dict]:
    return [{**asdict(h), **EXTRAS[h.id], "deal": "rent", "price": RENT.get(h.id, h.price),
             "title": TITLES.get(h.id, h.title), "rental": RENTALS[h.id]} for h in catalogue.LISTINGS]


def build(out: Path) -> None:
    static = ROOT / "app" / "static"
    for folder in ("css", "js", "img", "fonts"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    shutil.copy(static / "css" / "gloz.css", out / "css")
    shutil.copy(SRC / "demo.css", out / "css")
    shutil.copy(SRC / "rental.css", out / "css")
    for name in ("guard.js", "logic.js", "rental.js", "app.js", "owner.js"):
        shutil.copy(SRC / name, out / "js")
    shutil.copy(static / "img" / "favicon.svg", out / "img")
    for image in (static / "img" / "listings").glob("*-800.jpg"):
        shutil.copy(image, out / "img")
    for font in (static / "fonts").iterdir():
        shutil.copy(font, out / "fonts")
    data = json.dumps(demo_homes(), ensure_ascii=True)
    kinds = json.dumps(KINDS, ensure_ascii=True)
    zones = json.dumps({city: ZONES[city] for city in catalogue.CITIES}, ensure_ascii=True)
    owner = json.dumps(OWNER_UNITS, ensure_ascii=True)
    (out / "js" / "data.js").write_text(f"window.GLOZ_HOMES = {data};\nwindow.GLOZ_KINDS = {kinds};\nwindow.GLOZ_ZONES = {zones};\nwindow.GLOZ_OWNER = {owner};\n", encoding="utf-8")
    for name, html in pages().items():
        (out / name).write_text(html, encoding="utf-8")
    (out / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    (out / "_headers").write_text(HEADERS, encoding="utf-8")
    (out / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "demo" / "dist")
