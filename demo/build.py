"""Build the static, read-only demo of Gloz into demo/dist (published to GitHub Pages)."""

from __future__ import annotations

import json
import shutil
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "demo" / "src"
sys.path.insert(0, str(ROOT))

from app import listings as catalogue  # noqa: E402

CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
    "font-src 'self'; base-uri 'none'; form-action 'none'"
)


def page(name: str, title: str, body: str) -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if href == name else ""}>{label}</a>'
        for href, label in (("index.html", "Homes"), ("compare.html", "Compare"), ("agents.html", "For agents"))
    )
    kind = {"index.html": "browse", "home.html": "detail", "compare.html": "compare", "agents.html": "agents"}[name]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="no-referrer">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Gloz demo</title>
  <link rel="icon" href="img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="css/gloz.css">
  <link rel="stylesheet" href="css/demo.css">
  <script src="js/data.js" defer></script>
  <script src="js/logic.js" defer></script>
  <script src="js/app.js" defer></script>
</head>
<body data-page="{kind}">
  <a class="skip-link" href="#main">Skip to content</a>
  <p class="demo-bar">Demo with fictional homes. No accounts, no payments, nothing is sent anywhere.</p>
  <header class="site-header"><div class="shell header-row">
    <a class="brand" href="index.html"><span class="brand-word">Gloz</span></a>
    <nav class="demo-nav" aria-label="Main">{nav}<a href="https://github.com/Hsoja/Gloz" rel="noopener noreferrer">Code</a></nav>
  </div></header>
  <main id="main" class="shell demo-main">
<noscript><p>This demo needs JavaScript.</p></noscript>
{body}
  </main>
  <footer class="site-footer"><div class="shell">
    <p>Portfolio project and business concept. No property is for sale or rent and no plan is on sale.</p>
    <p>Your shortlist is a list of home ids kept only in this browser. "Clear shortlist" on the Compare page deletes it.</p>
    <p>Privacy and terms (draft, not legally reviewed): this demo collects nothing itself. GitHub, which hosts it, may log visitor IP addresses. Content is provided as an example only.</p>
  </div></footer>
</body>
</html>
"""


def options(values) -> str:
    return "".join(f'<option value="{v}">{v}</option>' for v in values)


def select(name: str, label: str, inner: str) -> str:
    return f'<div class="field"><label for="{name}">{label}</label><select id="{name}" name="{name}">{inner}</select></div>'


def field(name: str, label: str, attrs: str) -> str:
    return f'<div class="field"><label for="{name}">{label}</label><input id="{name}" name="{name}" {attrs}></div>'


def pages() -> dict[str, str]:
    browse = (
        '<h1 class="title-lg">Every home, drawn up clearly.</h1>'
        '<form id="filters" class="compare-form">'
        + field("q", "Neighbourhood or name", 'type="search" maxlength="60"')
        + select("deal", "Looking to", '<option value="">Buy or rent</option><option value="sale">Buy</option><option value="rent">Rent</option>')
        + select("city", "City", '<option value="">Any city</option>' + options(catalogue.CITIES))
        + field("maxPrice", "Maximum price", 'type="number" min="1" max="20000000"')
        + select("sort", "Sort", '<option value="">Featured</option><option value="price_asc">Price: low to high</option><option value="price_desc">Price: high to low</option>')
        + '</form><p id="count" role="status"></p><div id="results" class="card-grid"></div>'
    )
    detail = (
        '<p id="missing" hidden>That home is not in the demo. <a href="index.html">See all homes</a>.</p>'
        '<div id="home" hidden><div class="detail-grid"><div id="photo" class="detail-media"></div>'
        '<div class="panel"><h1 id="title" class="title-lg"></h1><p id="place" class="muted"></p><p id="price" class="price price-lg"></p>'
        '<button id="save" type="button" class="btn btn-primary"></button><a id="compare-link" class="text-link" href="compare.html">Compare with other homes</a></div></div>'
        '<p id="summary" class="prose section-flush"></p><ul id="features"></ul>'
        '<section id="payment" class="section-flush" hidden><h2 class="title">Monthly payment estimate</h2><form id="calc" class="compare-form">'
        + select("down", "Down payment", "".join(f'<option value="{v}"{" selected" if v == 20 else ""}>{v}%</option>' for v in (5, 10, 15, 20, 25, 35)))
        + select("years", "Amortization", "".join(f'<option value="{v}"{" selected" if v == 25 else ""}>{v} years</option>' for v in (15, 20, 25, 30)))
        + field("rate", "Interest rate (%)", 'type="number" min="0" max="20" step="0.05" value="5"')
        + '</form><p id="monthly" class="price price-lg" role="status"></p>'
        '<p class="fine-print">Illustration only, not a mortgage offer or financial advice. Leaves out taxes, insurance, fees and lending rules.</p></section></div>'
    )
    compare = (
        '<h1 class="title-lg">Compare homes</h1><p class="muted">Starts with your shortlist. Pick up to 3.</p><form id="pick" class="compare-form">'
        + "".join(select(f"home{i}", f"Home {i}", '<option value="">Choose a home</option>') for i in (1, 2, 3))
        + '<button id="clear" type="button" class="btn btn-outline">Clear shortlist</button></form>'
        '<div id="table-wrap" class="table-wrap"><table id="table" class="compare"></table></div><p id="nothing">Choose homes above to see them side by side.</p>'
    )
    plans = "".join(
        f'<section class="panel"><h2 class="title-sm">{name}</h2><p class="price">{cost}</p><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul><p class="fine-print">{note}</p></section>'
        for name, cost, items, note in (
            ("Home seeker", "$0", ("Search and filters", "Shortlist and comparison", "Payment estimate"), "Works in this demo."),
            ("Agent", "$39/mo", ("Up to 15 homes", "Anonymous shortlist counts", "Public agent page"), "Planned. Example price, not validated."),
            ("Brokerage", "$149/mo", ("Unlimited homes", "Team roles", "Neighbourhood report"), "Planned. Example price, not validated."),
        )
    )
    agents = (
        '<h1 class="title-lg">Free for home seekers. Paid tools for agents.</h1>'
        '<p class="lede">A business concept: nothing on this page is on sale.</p>'
        f'<div class="plans section-flush">{plans}</div>'
        '<section class="section-flush"><h2 class="title">Preview a listing</h2><p class="muted">See how a home would look. What you type stays on this screen and is not saved.</p>'
        '<div class="settings-grid"><form id="builder" class="panel" autocomplete="off">'
        + field("title", "Title", 'type="text" maxlength="60"')
        + field("area", "Location (no street address)", 'type="text" maxlength="60"')
        + field("price", "Price", 'type="number" min="0" max="20000000"')
        + '</form><div class="panel" aria-live="polite"><p id="pv-price" class="price price-lg"></p><h3 id="pv-title" class="home-card-title"></h3><p id="pv-area" class="muted"></p></div></div></section>'
        '<section class="section-flush"><h2 class="title">Revenue scenario</h2><form id="scenario" class="compare-form">'
        + field("agents", "Agents paying $39", 'type="number" min="0" max="10000" value="25"')
        + field("brokerages", "Brokerages paying $149", 'type="number" min="0" max="1000" value="3"')
        + '</form><p id="rev-month" class="price price-lg" role="status"></p><p id="rev-year" class="muted"></p>'
        '<p class="fine-print">Simple multiplication to explore the idea. It is not a forecast and there are no customers.</p></section>'
        '<section class="section-flush prose"><h2 class="title">Next steps before charging anyone</h2><ol>'
        "<li>Interview local agents about how they track buyer interest.</li>"
        "<li>Confirm which listing data may legally be used.</li>"
        "<li>Review privacy and consumer-protection duties.</li>"
        "<li>Then add agent accounts and hosted checkout.</li></ol></section>"
    )
    return {
        "index.html": page("index.html", "Homes", browse),
        "home.html": page("home.html", "Home", detail),
        "compare.html": page("compare.html", "Compare", compare),
        "agents.html": page("agents.html", "For agents", agents),
    }


def build(out: Path) -> None:
    static = ROOT / "app" / "static"
    for folder in ("css", "js", "img", "fonts"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    shutil.copy(static / "css" / "gloz.css", out / "css")
    shutil.copy(SRC / "demo.css", out / "css")
    for name in ("logic.js", "app.js"):
        shutil.copy(SRC / name, out / "js")
    shutil.copy(static / "img" / "favicon.svg", out / "img")
    for image in (static / "img" / "listings").glob("*-800.jpg"):
        shutil.copy(image, out / "img")
    for font in (static / "fonts").iterdir():
        shutil.copy(font, out / "fonts")
    data = json.dumps([asdict(h) for h in catalogue.LISTINGS], ensure_ascii=True)
    (out / "js" / "data.js").write_text(f"window.GLOZ_HOMES = {data};\n", encoding="utf-8")
    for name, html in pages().items():
        (out / name).write_text(html, encoding="utf-8")
    (out / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "demo" / "dist")
