#!/usr/bin/env python3
"""Write public/assets/css/icons.css with only the Bootstrap Icons that the site uses.

    python3 scripts/build_icons.py

The full icon font is 128 KB and came from another server, so icons turned into empty boxes
without a connection. This file holds the shapes themselves and is saved for offline use.
It reads the built pages in dist/, so run npm run build first, then this, then build again.
It needs an internet connection.
Only the Python standard library is used.
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.11.1"
SOURCE = f"https://cdn.jsdelivr.net/npm/bootstrap-icons@{VERSION}/icons/"

HEAD = f"""/* Made by scripts/build_icons.py. Do not edit by hand.
   Bootstrap Icons {VERSION}, Copyright (c) 2019-2023 The Bootstrap Authors, MIT License
   https://github.com/twbs/icons/blob/main/LICENSE */
.bi::before {{
  content: '';
  display: inline-block;
  width: 1em;
  height: 1em;
  vertical-align: -0.125em;
  background-color: currentColor;
  -webkit-mask: var(--icon) center / contain no-repeat;
  mask: var(--icon) center / contain no-repeat;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}

@media (forced-colors: active) {{
  .bi::before {{
    forced-color-adjust: none;
    background-color: CanvasText;
  }}
}}

"""


OWN = {"church"}


def used_icons():
    """Every bi-something in the built pages and the scripts."""
    pages = list((ROOT / "dist").rglob("*.html"))
    if not pages:
        sys.exit("No pages in dist/. Run npm run build first.")
    scripts = list((ROOT / "public/assets/js").glob("*.js"))
    return sorted({n for f in pages + scripts for n in re.findall(r"\bbi-([a-z0-9-]+)", f.read_text("utf-8"))})


def rule(name):
    with urlopen(f"{SOURCE}{name}.svg", timeout=30) as reply:
        svg = reply.read().decode("utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    inner = re.sub(r"\s*\n\s*", "", inner).replace('"', "'")
    data = quote(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'>{inner}</svg>", safe=" '=:/,;()-.")
    return f'.bi-{name} {{\n  --icon: url("data:image/svg+xml,{data}");\n}}\n'


def main():
    # Icons that Bootstrap Icons lacks are drawn in public/assets/css/duero.css
    names = [n for n in used_icons() if n not in OWN]
    with ThreadPoolExecutor(8) as pool:
        rules = list(pool.map(rule, names))
    (ROOT / "public/assets/css/icons.css").write_text(HEAD + "\n".join(rules), encoding="utf-8")
    print(f"{len(names)} icons written to public/assets/css/icons.css")


if __name__ == "__main__":
    sys.exit(main())
