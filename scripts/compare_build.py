#!/usr/bin/env python3
"""Compare two builds of the site, page by page. Standard library only.

    python3 scripts/compare_build.py OLD_DIR [NEW_DIR]      NEW_DIR defaults to dist/

Made to check the move from scripts/build_pages.py to Astro: every page and generated file in
OLD_DIR must have the same content at the same path in NEW_DIR.

Pages are compared as HTML, not as bytes: tags, attributes in any order, text with entities
decoded and each run of whitespace read as one space. A whitespace-only gap between two tags
counts, because between inline elements it is a visible space. The line break after </html> does
not. With --loose such gaps and the spaces at the ends of a text are ignored too, which shows only
differences in words and markup.

translations.js, search.json, the manifest, robots.txt and sitemap.xml are compared as text
(JSON as data). In sw.js the cache version is left out, because it is a hash of the pages'
bytes, and the precache list is compared on its own. A "?v=" mark that differs is reported once
per file it points at, not on every page.
"""
import argparse
import difflib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
MARK = re.compile(r"([\w./-]+)\?v=([0-9a-f]+)")


class Tokens(HTMLParser):
    def __init__(self, loose):
        super().__init__(convert_charrefs=True)
        self.loose, self.out, self.text = loose, [], ""

    def flush(self):
        text = re.sub(r"\s+", " ", self.text)
        self.text = ""
        if self.loose:
            text = text.strip()
        if text:
            self.out.append(("text", text))

    def handle_starttag(self, tag, attrs):
        self.flush()
        self.out.append(("start", tag, tuple(sorted((k, v or "") for k, v in attrs))))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        self.flush()
        if tag not in VOID:
            self.out.append(("end", tag))

    def handle_data(self, data):
        self.text += data

    def handle_comment(self, data):
        self.flush()
        self.out.append(("comment", data.strip()))

    def handle_decl(self, decl):
        self.flush()
        self.out.append(("decl", decl.lower()))

    def close(self):
        super().close()
        self.flush()


def tokens(text, loose):
    p = Tokens(loose)
    p.feed(text.strip())  # the line break after </html> is not part of the page
    p.close()
    return p.out


def show(tok):
    if tok[0] == "start":
        attrs = "".join(f' {k}="{v}"' for k, v in tok[2])
        return f"<{tok[1]}{attrs}>"
    if tok[0] == "end":
        return f"</{tok[1]}>"
    if tok[0] == "text":
        return repr(tok[1])
    return f"<{tok[0]} {tok[1]}>"


def marks(text):
    """{file: mark}, with the file named from the site's root whatever the page's depth"""
    return {re.sub(r"^(\.\./|/)+", "", path): v for path, v in MARK.findall(text)}


def strip_marks(text):
    return MARK.sub(r"\1?v=*", text)


def sw_parts(text):
    version = re.search(r"var CACHE_VERSION = '([^']*)'", text)
    listing = re.search(r"var PRECACHE_URLS = (\[.*?\])\.map", text, re.S)
    rest = text.replace(version.group(0), "var CACHE_VERSION = '*'").replace(listing.group(1), "[*]")
    paths = re.findall(r"'([^']*)'", listing.group(1))
    return version.group(1), paths, rest


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("old", type=Path)
    ap.add_argument("new", type=Path, nargs="?", default=Path(__file__).resolve().parent.parent / "dist")
    ap.add_argument("--loose", action="store_true", help="ignore whitespace between tags and at the ends of text")
    ap.add_argument("--show", type=int, default=6, help="differences to print per file")
    a = ap.parse_args()

    old_files = sorted(f.relative_to(a.old) for f in a.old.rglob("*") if f.is_file() and f.name != ".DS_Store")
    pages = [f for f in old_files if f.suffix == ".html"]
    other = [f for f in old_files if f.suffix != ".html"]
    differ, missing, mark_diff = [], [], {}

    def note_marks(old_text, new_text):
        mo, mn = marks(old_text), marks(new_text)
        for path in mo.keys() | mn.keys():
            if mo.get(path) != mn.get(path):
                mark_diff[path] = (mo.get(path), mn.get(path))

    for rel in pages:
        new = a.new / rel
        if not new.is_file():
            missing.append(rel)
            continue
        old_text, new_text = (a.old / rel).read_text("utf-8"), new.read_text("utf-8")
        note_marks(old_text, new_text)
        to, tn = tokens(strip_marks(old_text), a.loose), tokens(strip_marks(new_text), a.loose)
        if to == tn:
            continue
        differ.append(rel)
        print(f"\n--- {rel}")
        shown = 0
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, to, tn, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            context = " ".join(show(t) for t in to[max(0, i1 - 3):i1])
            print(f"  after: {context[-160:]}")
            for t in to[i1:i2]:
                print(f"  - {show(t)[:200]}")
            for t in tn[j1:j2]:
                print(f"  + {show(t)[:200]}")
            shown += 1
            if shown >= a.show:
                print("  ...")
                break

    for rel in other:
        new = a.new / rel
        if not new.is_file():
            missing.append(rel)
            continue
        old_text, new_text = (a.old / rel).read_text("utf-8"), new.read_text("utf-8")
        if rel.name == "sw.js":
            (vo, po, ro), (vn, pn, rn) = sw_parts(old_text), sw_parts(new_text)
            note_marks("\n".join(po), "\n".join(pn))
            if [strip_marks(p) for p in po] != [strip_marks(p) for p in pn]:
                differ.append(rel)
                print(f"\n--- {rel}: precache list differs\n  old: {po}\n  new: {pn}")
            elif ro != rn:
                differ.append(rel)
                print(f"\n--- {rel}: code differs")
                print("".join(difflib.unified_diff(ro.splitlines(True), rn.splitlines(True), n=1)))
            print(f"\n{rel}: cache version {vo} -> {vn} (a hash of the precached files' bytes)")
            continue
        if rel.suffix in (".json", ".webmanifest"):
            same = json.loads(old_text) == json.loads(new_text)
            if same and old_text != new_text:
                print(f"\n{rel}: same data, different layout")
        else:
            same = old_text == new_text
        if not same:
            differ.append(rel)
            print(f"\n--- {rel}")
            print("".join(list(difflib.unified_diff(old_text.splitlines(True), new_text.splitlines(True), n=1))[:60]))

    if mark_diff:
        print("\n?v= marks that differ (the file's bytes changed):")
        for path, (o, n) in sorted(mark_diff.items()):
            print(f"  {path}: {o} -> {n}")
    print(f"\n{len(pages)} pages and {len(other)} other files compared"
          f"{' (loose)' if a.loose else ''}: {len(differ)} differ, {len(missing)} missing")
    for rel in missing:
        print(f"  missing: {rel}")
    return 1 if differ or missing else 0


if __name__ == "__main__":
    sys.exit(main())
