"""The public static demo must stay free of secrets, network calls and HTML injection."""

import re
import runpy
from pathlib import Path

BUILD = Path(__file__).resolve().parent.parent / "demo" / "build.py"


def test_demo_build_is_static_and_safe(tmp_path):
    runpy.run_path(str(BUILD))["build"](tmp_path)
    for name in ("index.html", "home.html", "compare.html", "agents.html"):
        html = (tmp_path / name).read_text()
        assert "default-src 'none'" in html and "unsafe-inline" not in html
        assert 'type="password"' not in html and 'type="email"' not in html and "action=" not in html.replace("form-action", "")
        assert "Demo con departamentos ficticios." in html and "connect-src 'none'" in html
        for link in re.findall(r'<a [^>]*href="https?://[^>]*>', html):
            assert 'rel="noopener noreferrer"' in link
        ids = re.findall(r' id="([^"]+)"', html)
        assert len(ids) == len(set(ids))
        assert " style=" not in html and not re.search(r"\son\w+=", html)
    scripts = "".join((tmp_path / "js" / n).read_text() for n in ("app.js", "logic.js", "data.js", "guard.js", "rental.js", "owner.js"))
    for banned in ("innerHTML", "eval(", "new Function", "fetch(", "XMLHttpRequest", "sendBeacon", "document.write"):
        assert banned not in scripts
    published = {p.suffix for p in tmp_path.rglob("*") if p.is_file()}
    assert published <= {".html", ".css", ".js", ".jpg", ".svg", ".woff2", ".txt", ""}


def test_every_listing_has_fictional_demo_fields():
    module = runpy.run_path(str(BUILD))
    homes = module["demo_homes"]()
    assert {h["id"] for h in homes} == set(module["EXTRAS"])
    for home in homes:
        assert home["days"] > 0 and 0 < home["x"] < 600 and 0 < home["y"] < 360
        assert home["oldPrice"] is None or home["oldPrice"] > home["price"]


def test_rental_data_is_complete_and_the_simulator_stores_nothing(tmp_path):
    module = runpy.run_path(str(BUILD))
    for home in module["demo_homes"]():
        assert home["deal"] == "rent" and home["rental"]["deposit"] == home["price"] < 20_000
        assert home["oldPrice"] is None or home["oldPrice"] > home["price"]
    module["build"](tmp_path)
    owner = (tmp_path / "js" / "owner.js").read_text()
    assert "localStorage" not in owner and "sessionStorage" not in owner
    html = (tmp_path / "index.html").read_text()
    assert 'type="file"' not in html and 'type="tel"' not in html and 'type="text"' not in html


def test_the_demo_is_rentals_only_and_keeps_the_page_order(tmp_path):
    runpy.run_path(str(BUILD))["build"](tmp_path)
    text = "".join(p.read_text() for p in tmp_path.rglob("*") if p.suffix in {".html", ".js"})
    for word in (r"\bcasas?\b", r"\bcompr(a|ar|as)\b", r"\bventa\b", r"hipoteca", r"enganche"):
        assert not re.search(word, text, re.IGNORECASE), word
    html = (tmp_path / "index.html").read_text()
    order = ['class="display"', 'class="modes"', 'class="search-bar"', 'id="sheet"', 'id="map-box"', 'id="results"',
             'id="comparar"', 'id="estafas"', 'id="idea"', "<footer"]
    positions = [html.index(mark) for mark in order]
    assert positions == sorted(positions)


def test_security_headers_are_published_for_cloudflare(tmp_path):
    runpy.run_path(str(BUILD))["build"](tmp_path)
    headers = (tmp_path / "_headers").read_text()
    for line in ("X-Frame-Options: DENY", "X-Content-Type-Options: nosniff", "frame-ancestors 'none'", "Strict-Transport-Security"):
        assert line in headers
    assert "unsafe" not in headers
    assert "Página no encontrada" in (tmp_path / "404.html").read_text()


def test_the_old_address_only_redirects_to_the_fixed_site(tmp_path):
    module = runpy.run_path(str(BUILD.with_name("redirect.py")))
    module["build"](tmp_path)
    for name in module["PAGES"]:
        html = (tmp_path / name).read_text()
        assert "default-src 'none'" in html and 'url=https://hsoja-gloz.pages.dev/' in html
    script = (tmp_path / "redirect.js").read_text()
    assert 'location.replace("https://hsoja-gloz.pages.dev/" + known' in script
