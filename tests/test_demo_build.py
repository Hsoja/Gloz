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
        assert " style=" not in html and not re.search(r"\son\w+=", html)
    scripts = "".join((tmp_path / "js" / n).read_text() for n in ("app.js", "logic.js", "data.js"))
    for banned in ("innerHTML", "eval(", "new Function", "fetch(", "XMLHttpRequest", "sendBeacon", "document.write"):
        assert banned not in scripts
    published = {p.suffix for p in tmp_path.rglob("*") if p.is_file()}
    assert published <= {".html", ".css", ".js", ".jpg", ".svg", ".woff2", ".txt", ""}
