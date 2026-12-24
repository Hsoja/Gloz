"""Pages that send visitors of the old GitHub Pages address to the Cloudflare site.

Build with `python demo/redirect.py <folder>`. Publishing the folder is a manual step.
"""

from __future__ import annotations

import sys
from pathlib import Path

TARGET = "https://hsoja-gloz.pages.dev/"
PAGES = ("index.html", "home.html", "compare.html", "agents.html", "404.html")
CSP = "default-src 'none'; script-src 'self'; base-uri 'none'; form-action 'none'"
# The target is a constant: only the page name, query and anchor come from the old address.
SCRIPT = f"""(function () {{
  "use strict";
  var page = location.pathname.split("/").pop();
  var known = ["home.html", "compare.html", "agents.html"].indexOf(page) !== -1 ? page : "";
  location.replace("{TARGET}" + known + location.search + location.hash);
}})();
"""


def html(name: str) -> str:
    target = TARGET + ("" if name in ("index.html", "404.html") else name)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="no-referrer">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Gloz se mudó</title>
  <script src="/Gloz/redirect.js"></script>
  <meta http-equiv="refresh" content="2; url={target}">
</head>
<body>
  <p>La demo de Gloz ahora está en <a href="{target}" rel="noopener noreferrer">hsoja-gloz.pages.dev</a>.</p>
</body>
</html>
"""


def build(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name in PAGES:
        (out / name).write_text(html(name), encoding="utf-8")
    (out / "redirect.js").write_text(SCRIPT, encoding="utf-8")
    (out / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path(sys.argv[1]))
