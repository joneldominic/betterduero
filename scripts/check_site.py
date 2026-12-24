#!/usr/bin/env python3
"""Check the built site in dist/. Standard library only.

    npm run build && python3 scripts/check_site.py

Looks at: same strings in all three languages, links and anchors inside the site, one h1 per page,
unique ids, alt text, labels, phone links that match the number shown, leftovers from the Better
Solano site, valid JSON, and the size of our own files on a first visit. It does not open the
links to other sites, and it is not a replacement for Lighthouse or a real screen reader.
"""
import gzip
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SKIP = {"node_modules", ".git", ".astro"}
VOID = {"meta", "link", "img", "input", "br", "hr"}
problems = []


def bad(where, what):
    problems.append(f"{where}: {what}")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.assets, self.keys, self.heads = [], [], [], [], []
        self.fors, self.fields, self.stack, self.tel, self.text = set(), [], [], None, ""
        self.issues, self.title = [], ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if "id" in a:
            self.ids.append(a["id"])
        self.keys += [v for k, v in attrs if k in ("data-title",) or k.startswith("data-i18n")]
        if tag == "a":
            self.links.append(a.get("href", ""))
            if a.get("href", "").startswith("tel:"):
                self.tel, self.text = a["href"][4:], ""
            if a.get("target") == "_blank" and "noopener" not in a.get("rel", ""):
                self.issues.append(f"new-tab link without noopener: {a['href']}")
        if tag in ("script", "img", "iframe") and a.get("src"):
            self.assets.append(a["src"])
        if tag == "link" and a.get("rel") in ("stylesheet", "icon", "manifest", "preload"):
            self.assets.append(a["href"])
        if tag == "img" and "alt" not in a:
            self.issues.append(f"image without alt: {a.get('src')}")
        if tag == "iframe" and not a.get("title"):
            self.issues.append("iframe without a title")
        if tag == "button" and "type" not in a:
            self.issues.append("button without a type")
        if tag == "label":
            self.fors.add(a.get("for"))
        if tag in ("input", "select") and "aria-label" not in a:
            self.fields.append(a.get("id"))
        if re.fullmatch("h[1-6]", tag):
            self.heads.append(int(tag[1]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack.pop() != tag:
            self.issues.append(f"tags do not nest properly near </{tag}>")
        if tag == "a" and self.tel:
            shown = re.sub(r"\D", "", self.text)
            if shown != self.tel:
                self.issues.append(f"phone link {self.tel} shows {self.text.strip()}")
            self.tel = None

    def handle_data(self, data):
        if self.tel:
            self.text += data


def files(*suffixes, root=DIST):
    return [f for f in sorted(root.rglob("*")) if f.suffix in suffixes and not SKIP & set(f.relative_to(ROOT).parts)]


def sources(*suffixes):
    """The files people edit: everything but node_modules and the build"""
    return [f for f in files(*suffixes, root=ROOT) if f.relative_to(ROOT).parts[0] != "dist"]


def main():
    if not (DIST / "index.html").is_file():
        sys.exit("No dist/index.html. Run npm run build first.")
    strings = {c: json.loads((ROOT / f"i18n/{c}.json").read_text("utf-8")) for c in ("en", "fil", "ceb")}
    for c, s in strings.items():
        for k in strings["en"].keys() ^ s.keys():
            bad(f"i18n/{c}.json", f"string does not match English: {k}")
        for k, v in s.items():
            if not v.strip():
                bad(f"i18n/{c}.json", f"empty string: {k}")
        print(f"{c}: {len(s)} strings")

    pages = {}
    for f in files(".html"):
        p = Page()
        p.feed(f.read_text("utf-8"))
        pages[f] = p
    for f, p in pages.items():
        name = f.relative_to(ROOT)
        for i in p.issues:
            bad(name, i)
        if p.stack:
            bad(name, f"tags left open: {p.stack}")
        for i in {x for x in p.ids if p.ids.count(x) > 1}:
            bad(name, f"id used twice: {i}")
        if p.heads.count(1) != 1:
            bad(name, f"{p.heads.count(1)} h1 headings")
        for a, b in zip(p.heads, p.heads[1:]):
            if b > a + 1:
                bad(name, f"heading jumps from h{a} to h{b}")
        for field in p.fields:
            if field not in p.fors:
                bad(name, f"form field without a label: {field}")
        for k in p.keys:
            if k not in strings["en"]:
                bad(name, f"unknown string: {k}")
        for url in p.links + p.assets:
            u = urlparse(url)
            if u.scheme or url.startswith("//"):
                continue
            path = unquote(u.path)
            target = (DIST / path.lstrip("/")) if path.startswith("/") else (f.parent / path if path else f)
            if target.is_dir():
                target = target / "index.html"
            target = target.resolve()
            if not target.is_file():
                bad(name, f"broken link: {url}")
            elif u.fragment and target in pages and u.fragment not in pages[target].ids:
                bad(name, f"link to a missing part of the page: {url}")

    # A number with one source must never appear without the note that says so
    content = json.loads((ROOT / "public/data/site-content.json").read_text("utf-8"))
    for h in content["hotlines"]:
        if h["confidence"] != "one_source":
            continue
        digits = [re.sub(r"\D", "", n) for n in h["numbers"]]
        for f in pages:
            text = f.read_text("utf-8")
            noted = "".join(e for e in re.findall(r'<li class="hotline-entry">.*?</li>', text, re.S) if 'data-i18n="conf-one"' in e)
            for number in digits + h["numbers"]:
                if text.count(number) != noted.count(number):
                    bad(f.relative_to(ROOT), f"unconfirmed number without its note: {number}")
        for f in files(".js", ".webmanifest") + [DIST / "data/search.json"]:
            if any(n in f.read_text("utf-8") for n in digits + h["numbers"]):
                bad(f.relative_to(ROOT), f"unconfirmed number outside the pages: {h['label']}")

    for f in files(".json", ".geojson", ".webmanifest") + sources(".json"):
        try:
            json.loads(f.read_text("utf-8"))
        except ValueError as e:
            bad(f.relative_to(ROOT), f"not valid JSON: {e}")
    for e in json.loads((DIST / "data/search.json").read_text("utf-8"))["entries"]:
        path, _, part = e["url"].partition("#")
        target = DIST / path / "index.html"
        if target not in pages or (part and part not in pages[target].ids):
            bad("data/search.json", f"broken link: {e['url']}")

    credit = re.compile(r"Better Solano|BetterSolano/bettersolano|Ramon Logan")
    left = re.compile(r"solano|vizcaya|ilocano|gaddang|bettersolano\.org|G-8777|0032 ?326|\(078\)", re.I)
    kinds = (".html", ".js", ".css", ".json", ".geojson", ".webmanifest", ".py", ".txt", ".astro", ".ts", ".mjs")
    for f in files(*kinds) + sources(*kinds) + [ROOT / "public/.htaccess"]:
        if f.name == "check_site.py":
            continue
        for n, line in enumerate(f.read_text("utf-8").splitlines(), 1):
            for m in left.finditer(credit.sub("", line)):
                bad(f"{f.relative_to(ROOT)}:{n}", f"left over from Better Solano: {m.group()}")

    # Bootstrap Icons in icons.css, and the few the site draws itself in duero.css
    drawn = {n for css in ("icons", "duero")
             for n in re.findall(r"^\.bi-([a-z0-9-]+) \{", (ROOT / f"public/assets/css/{css}.css").read_text("utf-8"), re.M)}
    for f in [*pages, *(ROOT / "public/assets/js").glob("*.js")]:
        if f.name != "translations.js":
            for name in sorted(set(re.findall(r"\bbi-([a-z0-9-]+)", f.read_text("utf-8"))) - drawn):
                bad(f.relative_to(ROOT), f"icon missing from icons.css, run scripts/build_icons.py: {name}")

    home = pages[DIST / "index.html"]
    own = [DIST / "index.html"] + [DIST / a.split("?")[0] for a in home.assets if "://" not in a]
    kb = sum(len(gzip.compress(f.read_bytes())) for f in own) / 1024
    print(f"{len(pages)} pages checked. First visit, our own files: {kb:.0f} KB compressed")

    print(f"{len(problems)} problems" if problems else "No problems found")
    print("\n".join(problems))
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
