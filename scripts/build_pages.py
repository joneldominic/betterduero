#!/usr/bin/env python3
"""Build the Better Duero pages.

    python3 scripts/build_pages.py

Reads   data/site.json, data/site-content.json, data/national-budget.json,
        data/barangay-boundaries.geojson and i18n/{en,fil,ceb}.json
Writes  every index.html, 404.html, offline.html, sw.js, manifest.webmanifest, robots.txt,
        assets/js/translations.js, data/search.json (and sitemap.xml once data/site.json has a url)

Only the Python standard library is used, so there is nothing to install. The page markup
follows Better Solano (MIT, Ramon Logan Jr.) so that both sites share one design.
Edit the JSON files or this script, run it, and commit the result. Do not edit the HTML by hand.
"""
import datetime as dt
import hashlib
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("en", "fil", "ceb")


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


SITE = read_json("data/site.json")
D = read_json("data/site-content.json")
BUDGET = read_json("data/national-budget.json")
CONTRACTS = read_json("data/dpwh-contracts.json")
NEWS = read_json("data/news.json")["items"]  # newest first
OSM = read_json("data/osm-places.json")  # made by scripts/pull_osm_places.py
AREA = {f["properties"]["psgc"]: f["properties"]["area_km2"] for f in read_json("data/barangay-boundaries.geojson")["features"]}
STR = {lang: read_json(f"i18n/{lang}.json") for lang in LANGS}
EN = STR["en"]
USED = set()
PAGES = []  # (path, title key, name for pages without a key), in the order they are built

ISSUES = SITE["repo"] + "/issues"
BUDGET_SEARCH = BUDGET["about"]["source"]
# When the budget lines were read, in Philippine time
BUDGET_DAY = (dt.datetime.fromisoformat(BUDGET["about"]["retrieved_at"]) + dt.timedelta(hours=8)).date().isoformat()


BUDGET_SOURCE = [{"label": "BetterGov.ph, CC BY 4.0", "url": BUDGET_SEARCH, "checked": BUDGET_DAY}]


# ---------------------------------------------------------------- small helpers


def en(key):
    USED.add(key)
    return EN[key]


def t(key, tag="span", cls=""):
    """An element whose text changes with the language. The HTML holds the English."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}">{escape(en(key))}</{tag}>'


def aria(key):
    return f'aria-label="{escape(en(key))}" data-i18n-aria="{key}"'


def asset(path):
    """A stylesheet or script with a mark that changes with its content. Without it, a visitor's
    browser can pair a new page with the old script it saved."""
    return f"{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]}"


def icon(name):
    return f'<i class="bi bi-{name}" aria-hidden="true"></i>'


def ext(url, inner, cls=""):
    """A link to another site. Says that it opens a new tab."""
    c = f' class="{cls}"' if cls else ""
    return (f'<a{c} href="{escape(url)}" target="_blank" rel="noopener noreferrer">{inner}'
            f'<span class="sr-only"> {t("new-tab")}</span></a>')


def tel(number):
    return "tel:" + re.sub(r"\D", "", number)


def peso(n):
    return f"₱{n:,.0f}"


def day(item):
    """The "checked" date of a source, as 2026-12-23 in the data and Dec 23, 2026 on the page."""
    try:
        d = dt.date.fromisoformat(item["checked"])
    except (KeyError, ValueError):
        raise SystemExit(f'Source "{item["label"]}" needs a "checked" date like 2026-12-23')
    return f"{d:%b} {d.day}, {d.year}"


def sources(items, extra=""):
    """A minimal line: the info icon, each source by its short name, then the date it was checked.
    The short name drops what is in brackets; the full name shows on hover and on data-sources/."""
    label = "source" if len(items) == 1 else "sources"
    days = [day(s) for s in items]

    def item(x, checked=""):
        short = re.sub(r"\s*\([^)]*\)", "", x["label"]).strip() or x["label"]
        full = f' title="{escape(x["label"])}"' if short != x["label"] else ""
        nowrap = " source-item--short" if len(short) <= 40 else ""
        return f'<span class="source-item{nowrap}"{full}>{ext(x["url"], escape(short))}{checked}</span>'

    # One unit per source, so a line breaks between sources and never inside "Checked Dec 23, 2026"
    if len(set(days)) == 1:
        parts = [item(x) for x in items] + [f'<span class="source-checked">{t("checked")} {days[0]}</span>']
    else:
        parts = [item(x, f' <span class="source-checked">({t("checked")} {d})</span>') for x, d in zip(items, days)]
    return (f'<p class="data-source">{icon("info-circle")} {t(label, "span", "sr-only")} '
            f'{" ".join(parts)}{extra}</p>')


def banner(text_key, extra="", label="disagree"):
    """A caveat the reader must see before the figures, such as sources that disagree: one band above them.
    With text_key None, extra holds the whole body after the label."""
    text = f" {t(text_key)}" if text_key else ""
    # No icon: the band and the bold label mark it, and the info icon is kept for sources
    return f'''<div class="banner" role="note">
        <div><p>{t(label, "strong")}{text}</p>{extra}</div>
      </div>'''


def go(href, key, external=False):
    """A short action link with an arrow, the same as "View officials" on the home page."""
    inner = f'{icon("arrow-right")} {t(key)}'
    return ext(href, inner, "home-section-link") if external else f'<a href="{href}" class="home-section-link">{inner}</a>'


def notice(heading, text):
    """A short note: a plain heading and its text."""
    return f'''<div class="notice">
        {heading}
        <div>{text}</div>
      </div>'''


def section(inner, cls="section", intro=None, intro_sub=None):
    head = ""
    if intro:
        sub = t(intro_sub, "p") if intro_sub else ""
        head = f'<div class="section-intro">{t(intro, "h2")}{sub}</div>'
    return f'''
    <section class="{cls}">
      <div class="container">
        {head}{inner}
      </div>
    </section>'''


# ---------------------------------------------------------------- page shell

NAV = [
    ("nav-home", "", []),
    ("nav-services", "services/", [
        ("home-services-all", "services/"),
        ("nav-business", "services/business/"),
        ("nav-tax", "services/tax-payments/"),
        ("nav-safety", "services/public-safety/"),
    ]),
    ("nav-government", "government/", [
        ("nav-officials", "government/"),
        ("nav-barangays", "government/barangays/"),
        ("nav-legislative", "legislative/"),
    ]),
    ("nav-statistics", "statistics/", []),
    ("nav-budget", "budget/", []),
    ("nav-places", "places/", [
        ("pl-title", "places/"),
        ("mp-title", "map/"),
    ]),
    ("nav-contact", "contact/", []),
]


def hotline(label):
    return next(h for h in D["hotlines"] if h["label"].startswith(label))


# Every page shows this bar with no room for a note, so only numbers that are national or that
# two sources agree on belong here. The others stay on the emergency and contact pages.
HOTLINE_BAR = [
    ("hot-emergency", "telephone-fill", hotline("National")),
    ("hot-police", "shield-fill", hotline("Duero Municipal Police")),
    (None, "exclamation-triangle-fill", hotline("MDRRMO")),
]
PLAIN_LABEL = {"MDRRMO Duero (disaster and rescue)": "MDRRMO"}
assert all(h["confidence"] != "one_source" for _, _, h in HOTLINE_BAR)


def nav_html(base, here):
    out = []
    for key, path, kids in NAV:
        inside = here == path or (path and here.startswith(path)) or here in [k[1] for k in kids]
        active = ' class="active"' if inside else ""
        current = ' aria-current="page"' if here == path else ""
        href = base + path or "./"
        if not kids:
            out.append(f'<li><a href="{href}"{active}{current} data-i18n="{key}">{escape(en(key))}</a></li>')
            continue
        items = "".join(
            f'<li><a href="{base}{p}" data-i18n="{k}">{escape(en(k))}</a></li>' for k, p in kids)
        out.append(
            f'<li class="has-dropdown"><a href="{href}"{active}{current} aria-haspopup="true" '
            f'aria-expanded="false" data-i18n="{key}">{escape(en(key))}</a>'
            f'<ul class="dropdown-menu">{items}</ul></li>')
    return "\n            ".join(out)


# The mark's shape, from the viewBox that scripts/build_logo.py wrote, so the page saves its space
MARK_SIZE = tuple(round(float(v)) for v in re.search(
    r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', (ROOT / "assets/images/logo/mark.svg").read_text()).groups())


def brand(base, mark, attrs=""):
    """The logo: the town's outline and the sun (scripts/build_logo.py), then the name in the site's font."""
    w, h = MARK_SIZE
    return (f'<img src="{base}assets/images/logo/{mark}.svg" alt="" class="logo-img" width="{w}" height="{h}" {attrs}/>'
            '<span class="brand-name" aria-hidden="true"><span>Better</span>'
            '<span>Duero <span class="brand-prov">Bohol</span></span></span>')


def shell(path, title_key, body, desc_key, css=(), js=(), base=None, sub_title=True, name=None, desc=None):
    """name and desc replace the two keys on pages called after a barangay, a name no language changes."""
    depth = path.count("/")
    if base is None:
        base = "../" * depth
    home = base or "./"
    bar = "\n            ".join(
        f'<a href="{tel(h["numbers"][0])}" class="hotline-item">{icon(ic)} '
        f'<span>{t(key) if key else PLAIN_LABEL[h["label"]]}: {h["numbers"][0]}</span></a>'
        for key, ic, h in HOTLINE_BAR)
    styles = "\n    ".join(
        f'<link rel="stylesheet" href="{base}{asset(f"assets/css/{c}.css")}" />'
        for c in ("icons", "style", *css, "responsive", "accessibility", "footer", "duero"))
    scripts = "\n    ".join(
        f'<script defer src="{base}{asset(f"assets/js/{s}.js")}"></script>'
        for s in ("translations", "i18n", "main", "info-bar", *js))
    title = name or en(title_key)
    desc = escape(desc or en(desc_key))
    data_title = f' data-title="{title_key}"' if title_key else ""
    full = title if not sub_title else f"{title} | Better Duero"
    title_tag = (f'<title data-i18n="{title_key}">{escape(title)}</title>' if not sub_title
                 else f"<title>{escape(full)}</title>")
    canon = ""
    if SITE["url"] and base != SITE["base_path"]:
        url = SITE["url"].rstrip("/") + "/" + path
        canon = f'\n    <link rel="canonical" href="{url}" />\n    <meta property="og:url" content="{url}" />'
    langs = "\n              ".join(
        f'<button type="button" class="btn btn-secondary btn-sm lang-btn" data-lang="{c}" lang="{c}" '
        f'aria-label="{n}">{c.upper()}</button>'
        for c, n in (("en", "English"), ("fil", "Filipino"), ("ceb", "Cebuano")))
    return f'''<!doctype html>
<html lang="en" data-base="{base}"{data_title}>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    {title_tag}
    <meta name="description" content="{desc}" />{canon}
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{escape(full)}" />
    <meta property="og:description" content="{desc}" />
    <meta property="og:locale" content="en_PH" />
    <meta property="og:site_name" content="Better Duero" />
    <meta name="theme-color" content="#0032a0" />
    <link rel="icon" type="image/svg+xml" href="{base}assets/images/logo/favicon.svg" />
    <link rel="manifest" href="{base}manifest.webmanifest" />
    <link rel="preload" href="{base}assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin />
    {styles}
  </head>
  <body>
    <a href="#main-content" class="skip-link" data-i18n="skip">{escape(en("skip"))}</a>

    <div class="notice-strip" role="region" aria-labelledby="site-notice">
      <div class="container">
        <span id="site-notice" data-i18n="notice-text">{escape(en("notice-text"))}</span>
        {ext(SITE["official_site"], t("notice-link"))}
      </div>
    </div>

    <div class="hotline-bar" role="region" {aria("aria-hotlines")}>
      <div class="container">
        <div class="hotline-inner">
          <div class="hotline-items">
            {bar}
          </div>
        </div>
      </div>
    </div>

    <header class="site-header">
      <div class="container header-inner">
        <div class="logo-container">
          <a href="{home}" class="brand" aria-label="Better Duero">{brand(base, "mark")}</a>
        </div>
        <nav class="main-nav" {aria("aria-main-nav")}>
          <ul>
            {nav_html(base, path if base != SITE["base_path"] else "-")}
          </ul>
        </nav>
        <div class="header-actions">
          <div class="lang-selector" role="group" {aria("aria-language")}>
              {langs}
          </div>
        </div>
      </div>
    </header>

    <div class="info-bar" role="complementary" {aria("aria-info-bar")}>
      <div class="container">
        <div class="info-bar-inner">
          <div class="info-bar-item info-bar-rates">{icon("currency-exchange")}
            <span class="rate-rotator"><span class="rate-display">1 USD = ₱ --</span></span></div>
          <div class="info-bar-item info-bar-weather">{icon("thermometer-half")}
            <span class="weather-location">Duero</span> <span class="weather-temp">--°C</span></div>
          <div class="info-bar-item info-bar-datetime">{icon("calendar3")}
            <span class="date-value">--- --, ----</span>
            <span class="datetime-separator" aria-hidden="true">•</span>
            {icon("clock")} <span class="time-value">--:-- --</span> <span class="time-label">PHT</span></div>
        </div>
      </div>
    </div>

    <main id="main-content" tabindex="-1">{body}
    </main>
{footer(base)}
    {scripts}
  </body>
</html>
'''


def footer(base):
    def li(key, href):
        return f'<li><a href="{base}{href}" data-i18n="{key}">{escape(en(key))}</a></li>'

    def lx(key, href):
        return f"<li>{ext(href, t(key))}</li>"

    quick = "".join([li("nav-safety", "services/public-safety/"), li("nw-title", "news/"), li("nav-services", "services/"),
                     li("nav-budget", "budget/"), li("footer-faq", "faq/"), li("footer-sitemap", "sitemap/")])
    res = "".join([lx("notice-link", SITE["official_site"]), lx("footer-province", "https://bohol.gov.ph/"),
                   lx("footer-foi", "https://www.foi.gov.ph/"), lx("footer-opendata", "https://data.gov.ph/"),
                   f'<li>{ext("https://bettergov.ph/", "BetterGov.ph")}</li>'])
    proj = "".join([li("footer-sources", "data-sources/"), li("footer-privacy", "privacy/"),
                    li("footer-terms", "terms/"), li("footer-accessibility", "accessibility/"),
                    lx("footer-code", SITE["repo"]), lx("footer-report", ISSUES)])
    return f'''
    <footer class="site-footer">
      <div class="container">
        <div class="footer-main-new">
          <div class="footer-brand">
            <p class="brand brand--footer footer-logo" aria-label="Better Duero" role="img">{brand(base, "mark-white", 'loading="lazy" ')}</p>
            {t("footer-tagline", "p", "footer-tagline")}
            {t("footer-disclaimer", "p", "footer-note")}
          </div>
          <div class="footer-column">
            {t("footer-quick", "h2")}
            <ul class="footer-links-new">{quick}</ul>
          </div>
          <div class="footer-column">
            {t("footer-resources", "h2")}
            <ul class="footer-links-new">{res}</ul>
          </div>
          <div class="footer-column">
            {t("footer-project", "h2")}
            <ul class="footer-links-new">{proj}</ul>
          </div>
        </div>
        <div class="footer-bottom-new">
          <div class="footer-copyright">
            <span class="footer-copyright-license">&copy; {SITE["updated"][:4]} Better Duero. MIT | CC BY 4.0</span>
            <span class="footer-copyright-text">{ext("https://www.exchangerate-api.com", t("footer-rates"))}</span>
            <span class="footer-copyright-text">{ext("https://open-meteo.com/", t("footer-weather"))}</span>
            <span class="footer-version">{icon("boxes")} v{SITE["version"]}</span>
          </div>
        </div>
      </div>
    </footer>
'''


def crumbs(path, title_key, parents=(), name=None):
    base = "../" * path.count("/")
    mid = "".join(
        f'<span aria-hidden="true">/</span><a href="{base}{p}" data-i18n="{k}">{escape(en(k))}</a>'
        for k, p in parents)
    here = (f'<span aria-current="page">{escape(name)}</span>' if name else
            f'<span aria-current="page" data-i18n="{title_key}">{escape(en(title_key))}</span>')
    return f'''
      <div class="container">
        <nav class="breadcrumbs" {aria("aria-breadcrumb")}>
          <a href="{base}" data-i18n="nav-home">{escape(en("nav-home"))}</a>{mid}<span aria-hidden="true">/</span>
          {here}
        </nav>
      </div>'''


def page_header(h1, desc):
    return f'''
      <section class="page-header">
        <div class="container">
          <div class="page-header-content">
            {t(h1, "h1")}
            {t(desc, "p", "page-header-desc")}
          </div>
        </div>
      </section>'''


def write(path, text):
    f = ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(re.sub(r"[ \t]+\n", "\n", text), encoding="utf-8")


def page(path, title_key, desc_key, body, **kw):
    PAGES.append((path, title_key, kw.get("name")))
    write(path + "index.html", shell(path, title_key, body.replace("{BASE}", "../" * path.count("/")), desc_key, **kw))


# ---------------------------------------------------------------- shared blocks

FILIPIZEN = {
    "fz-bill": ("receipt", "Business tax billing and payment"),
    "fz-rpt": ("house-door", "Real property tax billing and payment"),
    "fz-po": ("card-checklist", "Payment order billing"),
    "fz-new": ("plus-circle", "New business application"),
    "fz-renew": ("arrow-repeat", "Business renewal"),
}


def fz_url(key):
    return next(s["url"] for s in D["online_services"] if s["name"] == FILIPIZEN[key][1])


def online_section(keys):
    cards = "".join(ext(fz_url(k), f'''
            <span class="online-service-icon">{icon(FILIPIZEN[k][0])}</span>
            <span class="online-service-content">{t(k, "strong")}<br />{t(k + "-d")}</span>
            <span class="online-service-link">{icon("box-arrow-up-right")}</span>''', "online-service-card")
                    for k in keys)
    return f'''
      <section class="section online-services-section">
        <div class="container">
          <div class="online-services-header">
            <span class="online-badge">{icon("globe")} {t("svc-online-badge")}</span>
            {t("svc-online-h", "h2")}
            {t("svc-online-d", "p")}
          </div>
          <div class="online-services-grid">{cards}
          </div>
          {sources(D["online_services_sources"])}
        </div>
      </section>'''


HL = [  # string key, icon, key of a short description, content label
    ("hl-911", "telephone-fill", "hl-911-d", "National"),
    ("hl-pnp", "shield-fill", None, "Duero Municipal Police"),
    ("hl-mdrrmo", "exclamation-triangle-fill", None, "MDRRMO"),
    ("hl-bfp", "fire", None, "Duero Fire"),
    ("hl-rhu", "heart-pulse-fill", None, "Rural Health"),
    ("hl-8888", "megaphone-fill", "hl-8888-d", "Citizens"),
]
CONF = {"two_sources": ("conf-two", "two"), "one_source": ("conf-one", "one"), "national": ("conf-national", "nat")}


def hotline_cards(heading="h2"):
    out = []
    for key, ic, desc, label in HL:
        h = hotline(label)
        conf, cls = CONF[h["confidence"]]
        num = h["numbers"][0]
        mail = (f'<p>{icon("envelope")} <a href="mailto:{h["email"]}">{h["email"]}</a></p>'
                if h.get("email") else "")
        out.append(f'''
            <li class="hotline-entry">
              {t(key, heading)}
              <a class="hotline-number" href="{tel(num)}">{icon(ic)} {num}</a>{mail}
              {t(desc, "p") if desc else ""}
              {t(conf, "p", f"confidence confidence--{cls}")}
              {sources(h["sources"]) if h.get("sources") else ""}
            </li>''')
    return f'<ul class="hotline-list">{"".join(out)}\n          </ul>'


def barangay_lines(name):
    """The budget lines whose title names this barangay as a whole word."""
    return [l for l in BUDGET["lines"] if re.search(rf"\b{re.escape(name)}\b", l["title"])]


# ---------------------------------------------------------------- pages


def home():
    p = D["profile"]
    cards = [
        ("safety", "services/public-safety/", "telephone-fill"),
        ("business", "services/business/", "shop"),
        ("tax", "services/tax-payments/", "cash-coin"),
        ("officials", "government/", "people-fill"),
        ("barangays", "government/barangays/", "geo-alt-fill"),
        ("budget", "budget/", "bank"),
    ]
    grid = "".join(f'''
            <a href="{href}" class="home-service-card">
              <div class="home-service-icon">{icon(ic)}</div>
              <div class="home-service-content">
                {t("card-" + k, "h3")}
                {t("card-" + k + "-d", "p")}
              </div>
              <i class="bi bi-arrow-right home-service-arrow" aria-hidden="true"></i>
            </a>''' for k, href, ic in cards)

    def stat(href, ic, value, label, src):
        return f'''
            <a href="{href}" class="home-stat-card">
              <div class="home-stat-card-content">
                {value}
                {t(label, "span", "home-stat-card-label")}
                {t(src, "span", "home-stat-card-source")}
              </div>
            </a>'''

    v = '<span class="home-stat-card-value">{}</span>'
    stats = (
        stat("statistics/", "people-fill", v.format(f'{p["population_2024"]["value"]:,}'), "stat-pop", "stat-pop-src")
        + stat("government/barangays/", "geo-alt-fill", v.format(p["barangay_count"]["value"]), "stat-brgy", "stat-brgy-src")
        + stat("statistics/", "award-fill", t("stat-class-val", "span", "home-stat-card-value"), "stat-class", "stat-class-src")
        + stat("statistics/", "map-fill", t("stat-district-val", "span", "home-stat-card-value"), "stat-district", "stat-district-src"))
    lat, lng = p["municipal_hall_coordinates"]["lat"], p["municipal_hall_coordinates"]["lng"]
    timeline = "".join(f'''
              <li class="timeline-item">
                <div class="timeline-marker"></div>
                <div class="timeline-content">
                  <span class="timeline-year">{h["year"]}</span>
                  {t("hist-" + h["year"], "p")}
                  {sources(h["sources"])}
                </div>
              </li>''' for h in D["history"])
    for h in D["history"]:
        assert EN["hist-" + h["year"]].split(".")[0][:25] == h["text"].split(".")[0][:25], h["year"]
    m = D["officials"]["mayor"]
    body = f'''
      <section class="home-hero-v2">
        <div class="container">
          <div class="home-hero-v2-inner">
            <div class="home-hero-v2-text">
              {t("hero-title", "h1")}
              {t("hero-sub", "p")}
              <div class="home-hero-v2-actions">
                <a href="services/public-safety/" class="btn btn-primary">{icon("telephone-fill")} {t("hero-hotlines")}</a>
                <a href="services/" class="btn btn-outline" data-i18n="hero-browse">{escape(en("hero-browse"))}</a>
              </div>
            </div>
            <div class="home-hero-v2-search">
              <div class="home-search-box">
                <h2>{icon("search")} {t("hero-find")}</h2>
                <form class="search-form" role="search">
                  <div class="search-input-wrapper">
                    <input type="search" id="hero-search" class="service-search-input" placeholder="{escape(en("hero-placeholder"))}" data-i18n-placeholder="hero-placeholder" {aria("hero-search-aria")} autocomplete="off" />
                    <button type="submit" class="search-submit-btn" {aria("hero-search-btn")}>{icon("arrow-right")}</button>
                  </div>
                </form>
                <div class="home-search-tags">
                  {t("hero-popular")}
                  <a href="services/business/" data-i18n="card-business">{escape(en("card-business"))}</a>
                  <a href="services/tax-payments/" data-i18n="card-tax">{escape(en("card-tax"))}</a>
                  <a href="government/barangays/" data-i18n="nav-barangays">{escape(en("nav-barangays"))}</a>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="section">
        <div class="container">
          <div class="home-section-header">
            {t("home-services", "h2")}
            <a href="services/" class="home-section-link">{icon("arrow-right")} {t("home-services-all")}</a>
          </div>
          <div class="home-services-grid">{grid}
          </div>
        </div>
      </section>

      <section class="home-stats-v2">
        <div class="container">
          <div class="home-stats-v2-header">
            {t("home-glance", "h2")}
            <a href="statistics/" class="home-section-link">{icon("arrow-right")} {t("home-glance-link")}</a>
          </div>
          <div class="home-stats-v2-grid">{stats}
          </div>
        </div>
      </section>

      <section class="section weather-map-section">
        <div class="container">
          <div class="home-stats-v2-header">{t("home-weather", "h2")}</div>
          <div class="weather-map-grid">
            <div class="weather-column">
              <div id="weather-container" role="region" aria-live="polite" {aria("weather-now")}>{t("weather-loading", "p")}</div>
            </div>
            <div class="map-column">
              <div class="map-card">
                <div id="barangay-map" class="barangay-map" role="region" {aria("home-map-title")} data-psgc="all" data-pin="{lat},{lng}">{t("map-off", "p")}</div>
                <p class="map-attribution">{icon("geo-alt")} <span>{t("home-map-cap")}. {t("brgy-map-src")}</span></p>
                <p class="map-more"><a href="map/" class="home-section-link">{icon("arrow-right")} {t("mp-open")}</a></p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="section history-section">
        <div class="container">
          <div class="home-stats-v2-header"><h2>{icon("clock-history")} {t("home-history")}</h2></div>
          <div class="history-content">
            <ol class="history-timeline">{timeline}
            </ol>
            <div class="history-summary">
              <div class="history-card">{icon("flower1")}
                <div>{t("hist-tagline", "h3")}<p>{escape(p["tagline"]["value"])}</p></div></div>
              <div class="history-card">{icon("calendar-heart")}
                <div>{t("hist-fiesta", "h3")}{t("hist-fiesta-v", "p")}</div></div>
            </div>
          </div>
        </div>
      </section>

      <section class="section home-leadership-section">
        <div class="container">
          <div class="home-section-header">
            {t("home-lead", "h2")}
            <a href="government/" class="home-section-link">{icon("arrow-right")} {t("home-lead-link")}</a>
          </div>
          <div class="home-leadership-grid">
            <div class="home-leader-card">
              {t("role-mayor", "div", "home-leader-badge")}
              <h3><a href="government/officials/{slug(m["name"])}/">{escape(m["name"])}</a></h3>
              {t("mayor-since", "p")}
              {sources(m["sources"])}
            </div>
            <div class="home-leader-card">
              {t("role-vice", "div", "home-leader-badge")}
              <h3><a href="government/officials/{slug(D["officials"]["vice_mayor"]["name"])}/">{escape(D["officials"]["vice_mayor"]["name"])}</a></h3>
              {t("vice-note", "p")}
              {sources(D["officials"]["sangguniang_bayan_elected_2025"]["sources"])}
              {t("vice-src", "p", "data-source")}
            </div>
          </div>
        </div>
      </section>

      <section class="section home-news-section">
        <div class="container">
          <div class="home-section-header">
            {t("nw-title", "h2")}
            {go("news/", "nw-all")}
          </div>
          {news_list(NEWS[:3], "")}
        </div>
      </section>'''
    page("", "home-title", "hero-sub", body, js=("search", "weather", "barangay-map"), sub_title=False)


def blanks(*keys):
    """What people need to know, empty until someone confirms it."""
    return '<ul class="blank-list">' + "".join(
        f'<li class="blank-line">{t(k, "b")}{t("pending-title")}</li>' for k in keys) + "</ul>"


def service_blanks():
    return blanks("svc-req", "svc-fee", "svc-time", "svc-office")


def blank_groups(groups):
    """Several items, each with its own blanks: (heading HTML, field keys)."""
    return '<ul class="service-blanks">' + "".join(
        f"<li>{heading}{blanks(*keys)}</li>" for heading, keys in groups) + "</ul>"


def services():
    cats = [("cat-business", "biz-desc", "services/business/", "shop"),
            ("cat-tax", "tax-desc", "services/tax-payments/", "cash-coin"),
            ("cat-safety", "safe-desc", "services/public-safety/", "telephone-fill")]
    grid = "".join(f'''
            <a href="../{href}" class="home-service-card">
              <div class="home-service-icon">{icon(ic)}</div>
              <div class="home-service-content">{t(k, "h3")}{t(d, "p")}</div>
              <i class="bi bi-arrow-right home-service-arrow" aria-hidden="true"></i>
            </a>''' for k, d, href, ic in cats)
    missing = "".join(f'<li>{t(k, "h3")}{service_blanks()}</li>' for k in (
        "miss-cert", "miss-cedula", "miss-social", "miss-health", "miss-agri", "miss-infra", "miss-educ", "miss-env"))
    body = crumbs("services/", "svc-title") + page_header("svc-h1", "svc-desc")
    body += section(f'<div class="home-services-grid">{grid}</div>', intro="svc-cats")
    body += online_section(list(FILIPIZEN))
    body += section(f'<ul class="service-blanks">{missing}</ul>', intro="svc-missing-h", intro_sub="svc-missing-d")
    page("services/", "svc-title", "svc-desc", body)

    up = [("nav-services", "services/")]
    body = crumbs("services/business/", "biz-title", up) + page_header("biz-h1", "biz-desc")
    body += online_section(["fz-new", "fz-renew", "fz-bill"])
    body += section(t("biz-pending", "p") + service_blanks(), intro="biz-pending-h")
    page("services/business/", "biz-title", "biz-desc", body)

    body = crumbs("services/tax-payments/", "tax-title", up) + page_header("tax-h1", "tax-desc")
    body += online_section(["fz-rpt", "fz-bill", "fz-po"])
    tax_fields = ("blank-rate", "blank-due", "blank-discount", "blank-penalty")
    body += section(blank_groups([
        (t("tax-rpt", "h3"), tax_fields),
        (t("tax-biz", "h3"), tax_fields),
        (t("miss-cedula", "h3"), ("blank-amount", "blank-due", "blank-penalty"))]),
        intro="tax-pending-h", intro_sub="tax-pending")
    page("services/tax-payments/", "tax-title", "tax-desc", body)

    body = crumbs("services/public-safety/", "safe-title", up)
    body += page_header("safe-h1", "safe-desc")
    body += section(f'{t("safe-warn", "p")}\n        {hotline_cards()}')
    body += section(blank_groups([
        (t("safe-hosp", "h3"), ("st-name", "blank-phone", "blank-address")),
        (t("safe-amb", "h3"), ("blank-phone", "blank-runs")),
        (t("safe-evac", "h3"), ("blank-locations", "blank-contact"))])
        + "\n        " + t("safe-offline", "p", "data-source"), "section bg-alt", "safe-missing-h", "safe-missing")
    page("services/public-safety/", "safe-title", "safe-desc", body)


def government():
    o = D["officials"]
    m, vice = o["mayor"], o["vice_mayor"]
    council = o["sangguniang_bayan_elected_2025"]
    members = "".join(f'''
            <li class="official">{avatar(x)} <h3><a href="officials/{slug(x["name"])}/">{escape(x["name"])}</a></h3></li>''' for x in council["members"] if x["name"] != vice["name"])
    # Seats we know exist but not who holds them
    members += "".join(f'''
            <li class="official">{avatar({})} <div>{t("vice-tbc", "h3")}{role}</div></li>''' for role in (
        t("sb-open-seat", "p", "role"), '<p class="role">Liga ng mga Barangay President</p>',
        '<p class="role">SK Federation President</p>'))
    vm = D["profile"]["vision_mission"]
    body = crumbs("government/", "gov-title") + page_header("gov-h1", "gov-desc")
    body += section(f'''
        <div class="roster roster--lead">
          <div class="official">
            {avatar(m)}
            <div>
              {t("role-mayor", "p", "role")}
              <h3><a href="officials/{slug(m["name"])}/">{escape(m["name"])}</a></h3>
              {t("mayor-note", "p")}
              {sources(m["sources"])}
              {t("mayor-src", "p", "data-source")}
            </div>
          </div>
          <div class="official">
            {avatar(vice)}
            <div>
              {t("role-vice", "p", "role")}
              <h3><a href="officials/{slug(vice["name"])}/">{escape(vice["name"])}</a></h3>
              {t("vice-note", "p")}
              {sources(council["sources"])}
              {t("vice-src", "p", "data-source")}
            </div>
          </div>
        </div>
        <div style="margin-top: var(--spacing-md)">
        {banner("gov-conflict", sources([o["conflict"]["official_source"]]))}
        </div>''', "section bg-alt", "gov-exec")
    body += section(f'''
        <ul class="roster">{members}
        </ul>
        {sources(council["sources"])}''', intro="gov-sb", intro_sub="gov-sb-d")
    offices = blank_groups([(f'<h3 lang="en">{escape(x)}</h3>', ("blank-head", "blank-hours", "blank-phone", "blank-location"))
                            for x in D["offices"]["required"]])
    body += section(offices + sources(D["offices"]["sources"]), "section bg-alt", "gov-offices", "gov-offices-d")
    body += section(f'''
        <div class="grid grid-2">
          <div>{t("gov-vision", "h3")}<p lang="en">{escape(vm["vision"])}</p></div>
          <div>{t("gov-mission", "h3")}<p lang="en">{escape(vm["mission"])}</p></div>
        </div>
        {sources(vm["sources"])}''', intro="gov-vm-h")
    page("government/", "gov-title", "gov-desc", body)
    e = D["election_2025"]
    mayor_votes = next(x for x in e["vice_mayor"] if x["name"].split()[-1] == m["name"].split()[-1])
    official(m, "role-mayor", mayor_votes, e["vice_mayor"], "st-for-vice", "mayor-note", m["sources"] + e["sources"])
    for x in council["members"]:
        if x["name"] == vice["name"]:
            official(vice, "role-vice", x, council["members"], "st-for-sb", "vice-note", vice["sources"] + council["sources"])
            continue
        official(x, "gov-sb", x, council["members"], "st-for-sb", "gov-sb-d", council["sources"])


def salary(role):
    """The pay of a position, as a range. Stops the build if the town's class or the arithmetic changes."""
    sal = D["officials"]["salary"]
    assert sal["income_class"] == D["profile"]["income_class"]["value"], "Duero's income class changed: update the salary table"
    grade = str(sal["grades"][role])
    pay = [sal["fourth_class"][y][grade] for y in ("2025", "2026")]
    for y, amount in zip(("2025", "2026"), pay):
        assert abs(sal["national"][y][grade] * sal["percent_of_national"] / 100 - amount) < 1, (y, grade)
    return f'''<div class="salary">{t("sal-h", "h2")}
              <p class="salary-range">{peso(pay[0])} \u2013 {peso(pay[1])}</p>
              <p>Salary Grade {grade}, Step {sal["step"]}. {t("stat-class")}: {t("stat-class-val")}.</p>
              {t("sal-d", "p")}
              {sources(sal["sources"])}</div>'''


def official(who, role, ran, race, race_key, note, src):
    """One elected official: what the 2025 count shows, and blanks for what we have not found."""
    path = f'government/officials/{slug(who["name"])}/'
    elected = {x["name"] for x in D["officials"]["sangguniang_bayan_elected_2025"]["members"]}
    top = max(x["votes"] for x in race)

    def row(x):
        me = x is ran
        name = escape(x["name"])
        if not me and x["name"] in elected:
            name = f'<a href="../{slug(x["name"])}/">{name}</a>'
        return (f'<li{" class=here" if me else ""}><span>{name}</span> <strong>{x["votes"]:,}</strong>'
                f'<div class="bar-wrap"><div class="bar" style="width: {x["votes"] / top * 100:.1f}%"></div></div></li>')

    blanks = "".join(f'<li class="blank-line">{t(k, "h2")}{t("pending-title")}</li>' for k in ("off-committees", "nav-contact"))
    body = crumbs(path, None, [("gov-title", "government/")], who["name"])
    body += section(f'''
        <div class="barangay-detail">
          <div>
            <div class="roster--lead"><div class="official">{avatar(who)}
              <div>{t(role, "p", "role")}<h1>{escape(who["name"])}</h1></div></div></div>
            {t(note, "p")}
            {t({"role-vice": "vice-src", "role-mayor": "mayor-src"}[role], "p", "data-source") if role in ("role-vice", "role-mayor") else ""}
            {salary(role)}
            <ul class="blank-list">{blanks}</ul>
          </div>
          <div>
            {t("st-elec", "h2")}
            <p>{t("st-party")}: <strong>{escape(ran["party"])}</strong></p>
            {t(race_key, "h3")}
            <ul class="vote-list">{"".join(map(row, race))}</ul>
            {t("st-elec-d", "p")}
          </div>
        </div>
        {sources(src)}''')
    page(path, None, None, body, name=who["name"],
         desc=f'{who["name"]}, {EN[role]} of Duero, Bohol: party, votes in 2025 and sources.')


def barangays():
    tiles = "".join(f'''
            <li class="barangay-tile" id="brgy-{b["psgc"]}">
              <h3><a href="{b["slug"]}/">{b["name"]}</a></h3>
              <p>{barangay_type(b)}</p>
              <p><strong>{b["population_2024"]:,}</strong> {t("brgy-2024")}</p>
              <div class="official">{avatar(b["officials"]["captain"])}
                <p>Punong Barangay<br /><strong>{escape(b["officials"]["captain"]["name"])}</strong></p></div>
            </li>''' for b in D["barangays"])
    body = crumbs("government/barangays/", "brgy-title", [("nav-government", "government/")])
    body += page_header("brgy-h1", "brgy-desc")
    body += section(barangay_map(), intro="brgy-map")
    body += section(f'''
        <ul class="barangay-grid">{tiles}
        </ul>
        {sources(D["barangays_sources"])}
        {barangay_officials_note()}''', "section bg-alt", "brgy-list")
    page("government/barangays/", "brgy-title", "brgy-desc", body, js=("barangay-map",))
    for b in D["barangays"]:
        barangay(b)


def barangay_type(b):
    return t("brgy-" + b["type"]) + (", " + t("brgy-poblacion") if b["poblacion"] else "")


def barangay_officials_note():
    bo = D["barangay_officials"]
    return t("brgy-off", "p") + sources([bo["source"], bo["term_source"]])


def barangay_map(psgc=""):
    """The map of all barangays. With codes, it colors those."""
    src = [{"label": "philippines-psgc-shapefiles", "url": "https://github.com/faeldon/philippines-psgc-shapefiles",
            "checked": "2026-12-23"}]
    only = f' data-psgc="{psgc}"' if psgc else ""
    return f'''
        <div id="barangay-map" class="barangay-map" role="region" {aria("brgy-map" if psgc else "brgy-map-aria")}{only}>{t("map-off" if psgc else "brgy-map-off", "p")}</div>
        {t("brgy-map-src", "p", "data-source")}
        {sources(src)}'''


def barangay_facts(b, lines, built):
    now, then = b["population_2024"], b["population_2020"]
    town = sum(x["population_2024"] for x in D["barangays"])
    assert town == D["profile"]["population_2024"]["value"]
    rank = 1 + sum(x["population_2024"] > now for x in D["barangays"])
    change = (now / then - 1) * 100
    facts = [
        (t("stat-pop"), f"{now:,}", t("stat-pop-src")),
        (t("brgy-change"), f"{change:+.1f}%".replace("-", "\u2212"), f'{then:,} {t("brgy-2020")}'),
        (t("brgy-share"), f"{now / town * 100:.1f}%", f"{now:,} / {town:,}"),
        (t("brgy-rank"), f"{rank} / {len(D['barangays'])}", ""),
        (t("brgy-where"), barangay_type(b), ""),
        (t("st-land-tag"), f'{AREA[b["psgc"]]:.2f} km²', t("st-land-3")),
        (t("bud-title"), str(len(lines)), ""),
        (t("con-h"), str(len(built)), ""),
        ("PSGC", b["psgc"], ""),
    ]
    return '<dl class="facts">' + "".join(
        f'<div><dt>{label}</dt><dd>{value}</dd>{f"<dd class=note>{note}</dd>" if note else ""}</div>'
        for label, value, note in facts) + "</dl>" + sources(D["barangays_sources"])


def barangay(b):
    """One barangay: officials, map, budget lines and places."""
    path, name = f'government/barangays/{b["slug"]}/', "Barangay " + b["name"]
    # assets/js/barangay-map.js makes the same address from the name in the boundary file
    assert b["slug"] == b["name"].lower().replace(" ", "-"), b["slug"]
    o = b["officials"]
    council = "".join(f'<li class="official">{avatar({"name": x})} <h3>{escape(x)}</h3></li>' for x in o["council"])
    lines = sorted(barangay_lines(b["name"]), key=budget_order)
    spots = [s for s in D["tourist_spots"] if s["barangay"] == b["name"]]
    built = [c for c in CONTRACTS["contracts"] if re.search(rf"\b{re.escape(b['name'])}\b", c["description"], re.I)]
    body = crumbs(path, None, [("nav-government", "government/"), ("brgy-title", "government/barangays/")], name)
    body += f'''
      <section class="page-header">
        <div class="container">
          <div class="page-header-content">
            <h1>{name}</h1>
            <p class="page-header-desc">Duero, Bohol</p>
          </div>
        </div>
      </section>'''
    body += section(barangay_facts(b, lines, built), "section bg-alt", "st-title")
    body += section(f'''
        <div class="barangay-detail">
          <div>
            {t("nav-officials", "h2")}
            <div class="roster--lead"><div class="official">{avatar(o["captain"])}
              <div><p class="role">Punong Barangay</p><h3>{escape(o["captain"]["name"])}</h3></div></div></div>
            <ul class="roster">{council}
              <li class="official">{avatar({"name": o["sk"]})} <div><h3>{escape(o["sk"])}</h3><p class="role">SK Chairperson</p></div></li>
            </ul>
            {barangay_officials_note()}
          </div>
          <div>
            {t("brgy-map", "h2")}{barangay_map(b["psgc"])}
          </div>
        </div>''')
    found = (t("bud-read-1", "p") + "".join(map(budget_card, lines)) + sources(BUDGET_SOURCE)) if lines else t("brgy-no-lines", "p")
    body += section(found, "section bg-alt", "bud-title")
    if built:
        body += section(t("con-note", "p") + contract_list(built) + sources(CONTRACT_SOURCE), intro="con-h")
    if spots:
        body += section(f'<div class="grid grid-2">{"".join(place_card(x, "../") for x in spots)}</div>', intro="nav-places")
    page(path, None, None, body, css=("transparency-v2",), js=("barangay-map",), name=name,
         desc=f"Officials, map, population and national budget lines of {name}, Duero, Bohol.")


def legislative():
    blanks = "".join(f'<li class="blank-line">{t(k, "h2")}{t("pending-title")}</li>'
                     for k in ("leg-ord", "leg-res", "leg-eo", "leg-bids"))
    body = crumbs("legislative/", "leg-title", [("nav-government", "government/")])
    body += page_header("leg-h1", "leg-desc")
    site = [{"label": "duerobohol.gov.ph", "url": SITE["official_site"], "checked": "2026-12-23"}]
    body += section(f'''{t("leg-empty", "p")}
        <ul class="blank-list">{blanks}</ul>
        {sources(site)}''')
    body += section(f'{t("leg-foi", "p")}<p class="go-links">{go(ISSUES, "footer-report", True)} {go("https://www.foi.gov.ph/", "footer-foi", True)}</p>',
                    "section bg-alt", "leg-foi-h")
    page("legislative/", "leg-title", "leg-desc", body)


def statistics():
    p = D["profile"]
    pops = [(y, p[f"population_{y}"]["value"]) for y in (2015, 2020, 2024)]
    change = (pops[-1][1] / pops[0][1] - 1) * 100
    ranked = sorted(D["barangays"], key=lambda b: -b["population_2024"])
    top = ranked[0]["population_2024"]

    def row(i, b):
        w = round(b["population_2024"] / top * 100)
        # population.js reads these to switch the figure, sort the list and shade the map
        data = (f'data-psgc="{b["psgc"]}" data-p24="{b["population_2024"]}" data-p20="{b["population_2020"]}" '
                f'data-area="{AREA[b["psgc"]]}"')
        return (f'<div class="barangay-row" {data}><span class="rank">#{i}</span><span class="name"><a href="../government/barangays/{b["slug"]}/">{b["name"]}</a></span>'
                f'<div class="bar-wrap"><div class="bar" style="width: {w}%"></div></div>'
                f'<span class="pop">{b["population_2024"]:,}</span></div>')

    rows = [row(i, b) for i, b in enumerate(ranked, 1)]

    def metric(ic, value, label, src):
        return f'''
            <div class="metric-card">
              {value}
              {t(label, "div", "metric-label")}
              {t(src, "div", "metric-source")}
            </div>'''

    v = '<div class="metric-value">{}</div>'
    metrics = (metric("people-fill", v.format(f"{pops[-1][1]:,}"), "stat-pop", "stat-pop-src")
               + metric("geo-alt-fill", v.format(21), "stat-brgy", "stat-brgy-src")
               + metric("award-fill", t("stat-class-val", "div", "metric-value"), "stat-class", "stat-class-src")
               + metric("person-check-fill", v.format(f'{D["election_2025"]["registered_voters"]:,}'), "st-voters", "st-elec"))
    trend = ('<div class="trend-arrow" aria-hidden="true"><i class="bi bi-arrow-right"></i></div>').join(
        f'<div class="trend-stat{" trend-stat-current" if y == 2024 else ""}"><span class="trend-stat-label">{y}</span>'
        f'<span class="trend-stat-value">{n:,}</span></div>' for y, n in pops)
    trend += (f'<div class="trend-stat trend-stat-growth">{t("st-since", "span", "trend-stat-label")}'
              f'<span class="trend-stat-value">+{change:.1f}%</span></div>')

    def head(h2, sub=None):
        return f'<div class="section-header-minimal">{t(h2, "h2")}{t(sub, "p") if sub else ""}</div>'

    land = "".join(f'<tr><td>{c["value"]} km²</td><td>{t("st-land-" + str(i))}</td></tr>'
                   for i, c in enumerate(p["land_area_km2"]["candidates"], 1))
    e = D["election_2025"]

    def votes(caption, people):
        body_rows = "".join(f'<tr><td>{escape(x["name"])}</td><td>{escape(x["party"])}</td><td>{x["votes"]:,}</td></tr>' for x in people)
        return f'''
          <div class="table-responsive"><table class="data-table">
            {t(caption, "caption", "sr-only")}
            <thead><tr><th scope="col">{t("st-name")}</th><th scope="col">{t("st-party")}</th><th scope="col">{t("st-votes")}</th></tr></thead>
            <tbody>{body_rows}</tbody></table></div>'''

    def table(caption, columns, rows):
        cells = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
        return f'''
          <div class="table-responsive"><table class="data-table">
            {t(caption, "caption", "sr-only")}
            <thead><tr>{"".join(f'<th scope="col">{t(c)}</th>' for c in columns)}</tr></thead>
            <tbody>{cells}</tbody></table></div>'''

    dti = D["competitiveness"]
    latest = dti["years"][0]
    ranks = table("cmci-h", ("cmci-year", "cmci-rank", "cmci-score"), (
        (y["year"], f'<strong>{y["rank"]}</strong> / {y["towns"]}', f'{y["score"]:.2f}' if y["score"] else t("pending-title"))
        for y in dti["years"]))
    pillars = table("cmci-pillars", ("cmci-area", "cmci-rank", "cmci-score"), (
        (t(x["key"]), f'<strong>{x["rank"]}</strong> / {latest["towns"]}', f'{x["score"]:.2f} / 20') for x in dti["pillars"]))
    pop_src = p["population_2024"]["sources"] + p["population_2020"]["sources"]
    body = crumbs("statistics/", "st-title")
    body += f'''
      <section class="stats-hero"><div class="container"><div class="stats-hero-content">
        {t("st-h1", "h1")}{t("st-desc", "p")}
      </div></div></section>
      <section class="stats-metrics"><div class="container"><div class="metrics-grid">{metrics}
      </div></div></section>
      <section class="stats-section stats-trends"><div class="container">
        {head("st-growth", "st-growth-d")}
        <div class="trends-summary">{trend}</div>
        {sources(pop_src)}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("st-dist", "stat-pop-src")}
        <div class="dist-controls" hidden>
          <fieldset class="dist-choice">{t("st-show", "legend")}
            {"".join(f'<label><input type="radio" name="dist-measure" value="{m}"{" checked" if m == "pop" else ""} /> {t(k)}</label>'
                     for m, k in (("pop", "st-m-pop"), ("change", "brgy-change"), ("density", "st-m-dens")))}
          </fieldset>
          <label class="dist-sort">{t("st-sort")}
            <select name="dist-sort">{"".join(f'<option value="{v}">{t(k)}</option>' for v, k in (
                ("big", "st-sort-big"), ("small", "st-sort-small"), ("az", "st-sort-az")))}</select>
          </label>
        </div>
        <div class="dist-layout">
          <div class="distribution-list">{"".join(rows)}
          </div>
          <div class="dist-side">
            <div id="dist-map" class="barangay-map dist-map" role="region" {aria("st-dist-map")} hidden>{t("map-off", "p")}</div>
            {t("st-dist-hint", "p", "data-source dist-hint")}
          </div>
        </div>
        <div class="dist-note" data-measure="pop">{sources(p["population_2024"]["sources"])}</div>
        <div class="dist-note" data-measure="change" hidden>{t("st-change-note", "p")}{sources(D["barangays_sources"][:2])}</div>
        <div class="dist-note" data-measure="density" hidden>{t("st-dens-note", "p")}{sources(p["population_2024"]["sources"] + [p["land_area_km2"]["candidates"][2]["source"]])}</div>
      </div></section>
      <section class="stats-section"><div class="container">
        {head("cmci-h", "cmci-d")}
        <div class="barangay-detail">
          <div>{t("cmci-by-year", "h3")}{ranks}</div>
          <div><h3>{t("cmci-pillars")}, {dti["pillars_year"]}</h3>{pillars}</div>
        </div>
        {t("cmci-note", "p", "stats-note")}
        {sources(dti["sources"])}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("st-land-tag")}
        {banner("st-land-d")}
        <div class="table-responsive"><table class="data-table">
          {t("st-land", "caption", "sr-only")}
          <thead><tr><th scope="col">{t("st-area-col")}</th><th scope="col">{t("st-source-col")}</th></tr></thead>
          <tbody>{land}</tbody></table></div>
        {sources([c["source"] for c in p["land_area_km2"]["candidates"]])}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("st-elec", "st-elec-d")}
        <div class="stack">
          <div>{t("st-for-mayor", "h3")}{votes("st-for-mayor", e["mayor"])}</div>
          <div>{t("st-for-vice", "h3")}{votes("st-for-vice", e["vice_mayor"])}</div>
          <div>{t("st-for-sb", "h3")}{votes("st-for-sb", D["officials"]["sangguniang_bayan_elected_2025"]["members"])}</div>
        </div>
        {sources(e["sources"])}
      </div></section>'''
    page("statistics/", "st-title", "st-desc", body, css=("statistics",), js=("population",))


def group_of(line):
    codes = {f["code"] for f in line["flags"]}
    if "likely_other_town" in codes:
        return "pilar"
    return "shared" if "shared_with_other_town" in codes else "counted"


GROUP_TAG = {"counted": ("bud-counted", ""), "shared": ("bud-shared", " tag-group--out"),
             "pilar": ("bud-pilar", " tag-group--out")}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def budget_slug(l):
    """The address of a line's page: its title and first year, which stay the same when the data
    is refreshed. The id in the data does not."""
    words = slug(l["title"])[:70].strip("-")
    return f'{words}-{min(y for y, n in l["amounts_php"].items() if n)}'


def budget_order(l):
    """Newest budget year first, then the largest amount."""
    got = {y: n for y, n in l["amounts_php"].items() if n}
    return (-int(max(got)), -max(got.values()), l["title"])


def budget_flags(l, tag="h4"):
    if not l["flags"]:
        return ""
    keys = [f'flag-{f["code"]}' + (f'-{l["records_merged"]}' if f["code"] == "several_records_merged" else "")
            for f in l["flags"]]
    for k, f in zip(keys, l["flags"]):
        assert EN[k] == f["reason"], k
    items = "".join(t(k, "li") for k in keys)
    return f'''
            <div class="budget-flags">{notice(t("bud-check", tag), f"<ul>{items}</ul>")}</div>'''


def budget_card(l):
    got = [(y, n) for y, n in sorted(l["amounts_php"].items(), reverse=True) if n]
    key, cls = GROUP_TAG[group_of(l)]
    flags = budget_flags(l)
    year_tags = "".join(f'<span class="infra-tag-year">{y}</span>' for y, _ in got)
    amounts = "".join(f'<span class="infra-detail-value">{y}: {peso(n)}</span>' for y, n in got)
    return f'''
          <article class="infra-project-v5 budget-line" data-years="{" ".join(y for y, _ in got)}" data-flagged="{"yes" if l["flags"] else "no"}">
            <div class="infra-project-main">
              <div class="infra-project-tags">{year_tags}{t(key, "span", "tag-group" + cls)}</div>
              <h3 lang="en"><a href="{{BASE}}budget/{budget_slug(l)}/">{escape(l["title"])}</a></h3>
            </div>
            <div class="infra-project-details"><div class="infra-detail-row">
              <div class="infra-detail-col">{t("bud-agency", "span", "infra-detail-label")}<span class="infra-detail-value">{escape(l["department"])}</span></div>
              <div class="infra-detail-col infra-detail-cost">{t("bud-amount", "span", "infra-detail-label")}{amounts}</div>
            </div></div>{flags}
          </article>'''


def budget():
    lines = BUDGET["lines"]
    years = [str(y) for y in range(2020, 2027)]
    totals = {g: dict.fromkeys(years, 0) for g in ("counted", "shared", "pilar")}
    for l in lines:
        for y, n in l["amounts_php"].items():
            totals[group_of(l)][y] += n or 0
    # The totals in the budget file were worked out separately. Stop if they differ.
    assert totals["counted"] == BUDGET["summary"]["total_php_without_other_town_or_shared"]
    assert sum(len(l["flags"]) > 0 for l in lines) == D["national_budget"]["flagged"]
    top = max(totals["counted"].values())
    bars = "".join(f'''
          <li class="year-row"><strong>{y}</strong>
            <div class="bar-wrap"><div class="bar" style="width: {totals["counted"][y] / top * 100:.1f}%"></div></div>
            <strong>{peso(totals["counted"][y])}</strong></li>''' for y in years)

    cards = "".join(budget_card(l) for l in sorted(lines, key=budget_order))
    dis = BUDGET["about"]["disclaimer"]
    fd = D["full_disclosure"]
    year_opts = "".join(f'<option value="{y}">{y}</option>' for y in reversed(years))
    body = crumbs("budget/", "bud-title") + f'''
      <section class="trans-hero-v2"><div class="container"><div class="trans-hero-content-v2">
        {t("bud-h1", "h1")}{t("bud-desc", "p")}
      </div></div></section>'''
    body += section(banner(None, f'''
          <ul class="banner-list">{t("bud-read-1", "li")}{t("bud-read-2", "li")}{t("bud-read-3", "li")}</ul>
          <p>{t("bud-api-h", "strong")} <span lang="en">{escape(dis["title"])} {escape(dis["text"])}</span></p>
          <p>{go(dis["url"], "bud-api-link", True)}</p>''', "bud-read-h"))
    body += f'''
      <section class="section bg-alt"><div class="container">
        <div class="section-intro">{t("bud-totals", "h2")}{t("bud-totals-d", "p")}</div>
        <ul>{bars}
        </ul>
        <p>{t("bud-shared-note")}: <strong>{peso(totals["shared"]["2024"])}</strong></p>
        <p>{t("bud-pilar-note")}: <strong>{peso(totals["pilar"]["2026"])}</strong></p>
      </div></section>
      <section class="infra-section-v5"><div class="container">
        <div class="section-intro">{t("bud-lines", "h2")}</div>
        <form id="budget-filters" class="budget-filters" hidden>
          <div><label for="bf-q">{t("bud-filter-text")}</label>
            <input type="search" id="bf-q" name="q" placeholder="{escape(en("bud-filter-ph"))}" data-i18n-placeholder="bud-filter-ph" /></div>
          <div><label for="bf-year">{t("bud-filter-year")}</label>
            <select id="bf-year" name="year"><option value="" data-i18n="bud-filter-all-years">{en("bud-filter-all-years")}</option>{year_opts}</select></div>
          <div><label for="bf-show">{t("bud-filter-show")}</label>
            <select id="bf-show" name="show">
              <option value="" data-i18n="bud-show-all">{en("bud-show-all")}</option>
              <option value="yes" data-i18n="bud-show-flagged">{en("bud-show-flagged")}</option>
              <option value="no" data-i18n="bud-show-clear">{en("bud-show-clear")}</option></select></div>
          <button type="reset" class="btn btn-secondary" data-i18n="bud-reset">{en("bud-reset")}</button>
        </form>
        <p class="budget-count" aria-live="polite"><span id="budget-shown">{len(lines)}</span> {t("bud-count-of")} {len(lines)} {t("bud-count-lines")}</p>
        <p id="budget-none" hidden data-i18n="bud-none">{escape(en("bud-none"))}</p>{cards}
        {sources(BUDGET_SOURCE, " " + f'<a href="../data/national-budget.json" download data-i18n="bud-data-link">{escape(en("bud-data-link"))}</a>')}
      </div></section>'''
    b27 = D["budget_2027"]
    total = sum(x["amount_php"] for x in b27["lines"])
    items = "".join(f'<li><span>{t(x["key"])}</span> <strong>{peso(x["amount_php"])}</strong></li>' for x in b27["lines"])
    body += section(f'''
        <h3>{escape(b27["school"])}</h3>
        <ul class="amount-rows">{items}<li><span>{t("b27-total")}</span> <strong>{peso(total)}</strong></li></ul>
        {sources(b27["sources"])}''', "section bg-alt", "b27-h", "b27-d")
    body += section(f'''{contract_counts()}
        <p><a class="btn btn-primary" href="contracts/">{t("con-all")}</a></p>''', intro="con-h", intro_sub="con-desc")
    body += section(f'''{t("bud-fdp", "p")}
        <p>{go(fd["url"], "bud-fdp-link", True)}</p>''', "section bg-alt", "bud-fdp-h")
    page("budget/", "bud-title", "bud-desc", body, css=("transparency-v2",), js=("budget",))
    contracts()
    slugs = [budget_slug(l) for l in lines]
    assert len(set(slugs)) == len(slugs), "two budget lines would share an address"
    for l in sorted(lines, key=budget_order):
        budget_line(l)


PLACES = {"Immaculate Conception Church": "pl-church", "Lord of Pardon Hill": "pl-hill", "Camp Verde": "pl-camp",
          "Eskaya community": "pl-eskaya", "Anibongan Massacre site": "pl-anib", "Mt. Sagungan": "pl-sagungan"}


def avatar(person):
    """A round photo of an official, or a silhouette when we have no photo that we may use.
    To add one, put the file in assets/images/officials and give the person a "photo" in
    data/site-content.json with file, credit, license, license_url and url."""
    p = person.get("photo")
    if not p:
        return f'<span class="avatar">{icon("person-fill")}</span>'
    assert (ROOT / "assets/images/officials" / p["file"]).is_file(), p["file"]
    return (f'<figure class="avatar-photo"><img class="avatar" src="{{BASE}}assets/images/officials/{p["file"]}" '
            f'alt="{escape(person["name"])}" width="56" height="56" loading="lazy" /><figcaption>{t("pl-photo")} '
            f'{ext(p["url"], escape(p["credit"]))}, {ext(p["license_url"], escape(p["license"]))}</figcaption></figure>')


def photo(p, key):
    """A photo with its credit. Every field is required, so no photo goes up without a license."""
    size = f'width="{p["width"]}" height="{p["height"]}"'
    assert (ROOT / "assets/images/places" / p["file"]).is_file(), p["file"]
    return f'''<figure class="place-photo">
              <img src="{{BASE}}assets/images/places/{p["file"]}" alt="{escape(en(key))}" data-i18n-alt="{key}" {size} loading="lazy" />
              <figcaption>{t(key)}. {t("pl-photo")} {ext(p["url"], escape(p["credit"]))}, {ext(p["license_url"], escape(p["license"]))}</figcaption>
            </figure>'''


CONTRACT_STATUS = {"Completed": "con-done", "On-Going": "con-going", "For Procurement": "con-bidding",
                   "Not Yet Started": "con-waiting", "Terminated": "con-ended"}
CONTRACT_SOURCE = [{"label": "DPWH contract list, downloaded by BetterGov.ph on "
                    + day({"label": "DPWH", "checked": CONTRACTS["about"]["list_downloaded"]}),
                    "url": "https://budget.bettergov.ph/docs", "checked": CONTRACTS["about"]["retrieved"]}]


def contract_counts():
    n = {}
    for c in CONTRACTS["contracts"]:
        n[c["status"]] = n.get(c["status"], 0) + 1
    return '<dl class="facts">' + "".join(
        f"<div><dt>{t(key)}</dt><dd>{n[status]}</dd></div>" for status, key in CONTRACT_STATUS.items() if status in n) + "</dl>"


def contract_list(items):
    def row(c):
        progress = f' ({c["progress"]:g}%)' if c["status"] == "On-Going" else ""
        amount = peso(c["amount_php"]) if c["amount_php"] else t("con-no-amount")
        return f'''
          <li><p class="contract-line">{c["year"]} &middot; {t(CONTRACT_STATUS[c["status"]])}{progress} &middot; <strong>{amount}</strong></p>
            <p lang="en">{ext(c["url"], escape(c["description"]))}</p></li>'''
    return f'<ul class="contracts">{"".join(map(row, items))}</ul>'


def contracts():
    body = crumbs("budget/contracts/", "con-h", [("bud-title", "budget/")]) + page_header("con-h", "con-desc")
    body += section(f'''{contract_counts()}
        {t("con-note", "p")}
        {contract_list(CONTRACTS["contracts"])}
        {sources(CONTRACT_SOURCE)}''')
    page("budget/contracts/", "con-h", "con-desc", body)


def budget_line(l):
    """One budget line: amounts, flags, the barangays its title names, and lines that may repeat it."""
    path = f"budget/{budget_slug(l)}/"
    got = [(y, n) for y, n in sorted(l["amounts_php"].items(), reverse=True) if n]
    group = group_of(l)
    key, cls = GROUP_TAG[group]
    named = [b for b in D["barangays"] if l in barangay_lines(b["name"])]
    related = [x for x in BUDGET["lines"] if x["id"] in l.get("related_ids", [])]
    amounts = "".join(f'<li><span>{y}</span> <strong>{peso(n)}</strong></li>' for y, n in got)
    links = "".join(f'<li><a href="{{BASE}}government/barangays/{b["slug"]}/">Barangay {b["name"]}</a></li>' for b in named)
    places = f'{t("bud-brgys", "h2")}<ul class="link-list">{links}</ul>' if named else ""
    # A line that is probably another town's gets no map of Duero
    side = f'<div>{t("brgy-map", "h2")}{barangay_map(" ".join(b["psgc"] for b in named))}</div>' if named and group != "pilar" else ""
    body = crumbs(path, None, [("bud-title", "budget/")], ", ".join(y for y, _ in reversed(got)))
    body += f'''
      <section class="page-header budget-header">
        <div class="container">
          <div class="page-header-content">
            <h1 lang="en">{escape(l["title"])}</h1>
          </div>
        </div>
      </section>'''
    body += section(f'''
        <div class="{"barangay-detail" if side else "budget-single"}">
          <div class="stack">
            <div>{t("bud-amount", "h2")}
              <ul class="amount-list">{amounts}</ul>
              {t("bud-read-1", "p")}
              <p>{t(key, "span", "tag-group" + cls)}</p></div>
            <div>{t("bud-agency", "h2")}<p>{escape(l["department"])}</p></div>
            {budget_flags(l, "h2")}
            <div>{places}</div>
            {sources(BUDGET_SOURCE)}
          </div>
          {side}
        </div>''')
    if related:
        body += section("".join(map(budget_card, sorted(related, key=budget_order))), "section bg-alt", "bud-related")
    page(path, None, None, body, css=("transparency-v2",), js=("barangay-map",) if side else (), name=l["title"],
         desc=f'{l["title"]}: amounts by year, department and what still needs checking.')


def place_card(s, brgy="../government/barangays/"):
    """brgy: the way from this page to the barangay pages."""
    k = PLACES[s["name"]]
    where = (f'<p class="place-meta"><a href="{brgy}{slug(s["barangay"])}/">Barangay {escape(s["barangay"])}</a></p>'
             if s["barangay"] else "")
    unconf = t("pl-unconf", "p", "data-source") if s.get("barangay_source") else ""
    pic = photo(s["photo"], k + "-alt") if s.get("photo") else (
        f'<div class="place-photo place-photo--none">{icon("image")} {t("pl-nophoto")}</div>')
    return f'''
          <div class="service-item-card">
            {pic}
            <h3 class="service-item-title">{icon("geo-alt-fill")} {t(k)}</h3>
            {where}{t(k + "-d", "p")}{unconf}
            {blanks("svc-fee", "pl-hours")}
            {sources(s["sources"])}
          </div>'''


def places():
    cards = "".join(place_card(s) for s in D["tourist_spots"])
    f = D["fiesta"]
    body = crumbs("places/", "pl-title") + page_header("pl-h1", "pl-desc")
    body += section(f'''
        <div class="home-section-header">{t("nav-places", "h2")}
          <a href="../map/" class="home-section-link">{icon("arrow-right")} {t("mp-open")}</a></div>
        <div class="grid grid-2">{cards}
        </div>''')
    body += section(f'''
        <div class="grid grid-2">
          <div class="service-item-card"><h3 class="service-item-title">{icon("calendar-heart")} {t("pl-fiesta-h")}</h3>
            {t("pl-fiesta-d", "p")}{sources(f["sources"])}</div>
          <div class="service-item-card"><h3 class="service-item-title">{icon("music-note-beamed")} {t("pl-pasalamat")}</h3>
            {t("pl-pasalamat-d", "p")}{sources([f["also"]["source"]])}</div>
        </div>''', "section bg-alt", "pl-fiesta")
    page("places/", "pl-title", "pl-desc", body)


# The map explorer's groups, in order, with the color of their pins (assets/js/places-map.js reads data-color)
MAP_GROUPS = [("gov", "#0032a0"), ("barangay", "#0e7490"), ("health", "#15803d"), ("school", "#b45309"),
              ("church", "#7c3aed"), ("landmark", "#be123c")]


def places_map():
    """Public places from OpenStreetMap: a plain list by group, which places-map.js turns into an explorer."""
    path = "map/"
    brgy = "../government/barangays/"

    def item(x):
        name = (f'<h3 lang="en">{escape(x["name"])}</h3>' if x["name"] else
                f'{t("k-" + x["kind"], "h3")}{t("mp-noname", "p", "place-noname")}')
        where = (f' &middot; <a href="{brgy}{slug(x["barangay"])}/">Barangay {escape(x["barangay"])}</a>'
                 if x["barangay"] else "")
        osm = "https://www.openstreetmap.org/" + x["osm"]
        go = f'https://www.google.com/maps/dir/?api=1&destination={x["lat"]},{x["lng"]}'
        return f'''
            <li class="place-item" data-lat="{x["lat"]}" data-lng="{x["lng"]}">
              {name}
              <p class="place-meta">{t("k-" + x["kind"])}{where}</p>
              <p class="place-links">{ext(osm, t("mp-osm"))} | {ext(go, t("mp-directions"))}
                <button type="button" class="place-show" hidden>{t("mp-show")}</button></p>
            </li>'''

    groups, boxes = "", ""
    for cat, color in MAP_GROUPS:
        items = [x for x in OSM["places"] if x["category"] == cat]
        groups += f'''
          <section class="place-group" data-cat="{cat}" data-color="{color}">
            <h2><span class="place-dot" style="background: {color}" aria-hidden="true"></span>{t("pc-" + cat)} <span class="place-count">({len(items)})</span></h2>
            <ul class="place-items">{"".join(map(item, items))}
            </ul>
          </section>'''
        boxes += (f'<label><input type="checkbox" name="mp-cat" value="{cat}" checked />'
                  f'<span class="place-dot" style="background: {color}" aria-hidden="true"></span>{t("pc-" + cat)}'
                  f' <span class="place-count">({len(items)})</span></label>')
    about = OSM["about"]
    body = crumbs(path, "mp-title", [("nav-places", "places/")]) + page_header("mp-h1", "mp-desc")
    body += section(f'''
        {banner("mp-about", label="mp-unchecked")}
        <div class="explorer">
          <div class="explorer-panel">
            <div class="explorer-tools" hidden>
              <label class="explorer-search">{t("mp-search")}
                <input type="search" name="mp-q" autocomplete="off" {aria("mp-search")} /></label>
              <fieldset class="explorer-cats">{t("mp-groups", "legend")}{boxes}</fieldset>
              <p class="explorer-shown" aria-live="polite"><span class="explorer-n">{len(OSM["places"])}</span> {t("mp-shown")}
                <button type="button" class="explorer-all">{t("mp-all")}</button></p>
            </div>
            <div class="explorer-list">{groups}
              {t("mp-none", "p", "explorer-empty")}
            </div>
          </div>
          <div class="explorer-side">
            <div id="places-map" class="barangay-map explorer-map" role="region" {aria("mp-map")} hidden>{t("map-off", "p")}</div>
          </div>
        </div>
        {sources([about["source"]])}
        <p class="data-source">{t("mp-license")} {ext("https://www.openstreetmap.org/fixthemap", t("mp-fix"))}</p>''')
    page(path, "mp-title", "mp-desc", body, js=("places-map",))


def news_list(items, base):
    """Plain rows: the date and kind as small text, what happened, then its sources or the page it changed."""
    def row(x):
        d = dt.date.fromisoformat(x["date"])
        more = sources(x["sources"]) if x.get("sources") else ""
        return f'''
          <li class="news-item">
            <p class="news-when"><time datetime="{x["date"]}">{d:%b} {d.day}, {d.year}</time> &middot; {t("nw-" + x["kind"])}</p>
            {t(x["key"], "p", "news-text")}
            {more}<p class="news-link">{go(base + x["link"], "nw-see")}</p>
          </li>'''
    return f'<ul class="news-list">{"".join(map(row, items))}\n        </ul>'


def news():
    assert NEWS == sorted(NEWS, key=lambda x: x["date"], reverse=True), "data/news.json must be newest first"
    assert all(x.get("sources") for x in NEWS if x["kind"] == "news"), "every news item needs a source"
    body = crumbs("news/", "nw-title") + page_header("nw-h1", "nw-desc")
    body += section(news_list(NEWS, "../"))
    page("news/", "nw-title", "nw-desc", body)


def contact():
    c = D["profile"]["municipal_hall_coordinates"]
    pin = f'https://www.openstreetmap.org/?mlat={c["lat"]}&mlon={c["lng"]}#map=17/{c["lat"]}/{c["lng"]}'
    body = crumbs("contact/", "ct-title") + page_header("ct-h1", "ct-desc")
    body += section(hotline_cards("h3"), intro="safe-h1", intro_sub="safe-desc")
    body += section(t("ct-hall", "p") + blanks("blank-phone", "blank-email", "blank-hours")
                    + f'\n        <p class="go-links">{go(c["sources"][0]["url"], "ct-hall-link", True)} {go(pin, "ct-hall-map", True)}</p>',
                    "section bg-alt", "ct-hall-h")
    body += section(f'''{t("ct-site", "p")}
        <p>{ext(ISSUES, t("footer-report"), "btn btn-primary")}</p>
        {t("ct-site-warn", "p")}''', intro="ct-site-h")
    page("contact/", "ct-title", "ct-desc", body)


def faq():
    items = "".join(f'''
          <details class="faq-accordion">{t(f"faq-q{i}", "summary", "bi-chevron-down")}
            <div class="faq-answer">{t(f"faq-a{i}", "p")}</div></details>''' for i in range(1, 7))
    body = crumbs("faq/", "faq-title") + page_header("faq-title", "faq-desc")
    body += section(f'<div class="stack">{items}\n        </div>')
    page("faq/", "faq-title", "faq-desc", body)


def all_sources():
    """Every source in the content file, once each, in order of appearance."""
    seen, out = set(), []

    def walk(x):
        if isinstance(x, dict):
            if "url" in x and "label" in x and x["url"] not in seen:
                seen.add(x["url"])
                out.append(x)
            for k, v in x.items():
                if k != "hotlines_left_out":
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(D)
    return out


def data_sources():
    listed = all_sources() + [{"label": "BetterGov.ph budget search, GAA 2020 to 2026", "url": BUDGET_SEARCH,
                               "checked": BUDGET_DAY}]
    src = "".join(f'<li>{ext(s["url"], escape(s["label"]))} <span class="source-day">{t("checked")} {day(s)}</span></li>'
                  for s in listed)
    missing = "".join(t(f"ds-open-{i}", "li") for i in range(1, 10))
    # The template's credit. The footer does not repeat it, so keep it here and in LICENSE and NOTICE.md
    credits = f'<li>{ext("https://github.com/BetterSolano/bettersolano", t("ds-credit-1"))}</li>'
    credits += "".join(t(f"ds-credit-{i}", "li") for i in range(2, 5))
    body = crumbs("data-sources/", "ds-title") + page_header("ds-title", "ds-desc")
    body += section(f'<ul class="note-list">{missing}</ul>', "section bg-alt", "ds-open-h")
    body += section(f'<ul class="source-list">{src}</ul>', intro="ds-sources-h")
    body += section(f'<ul class="note-list">{credits}</ul>', "section bg-alt", "ds-credit-h")
    body += section(t("ds-lang", "p"), intro="ds-lang-h")
    page("data-sources/", "ds-title", "ds-desc", body)


def legal():
    def sec(h, inner):
        return f'\n            <section class="legal-section">{t(h, "h2")}{inner}</section>'

    def legal_page(path, title, desc, inner):
        body = crumbs(path, title) + f'''
      <section class="legal-hero"><div class="container"><div class="legal-hero-content">
        {t(title, "h1")}{t(desc, "p")}
      </div></div></section>
      <section class="legal-content"><div class="container"><article class="legal-article">{inner}
      </article></div></section>'''
        page(path, title, desc, body, css=("legal",))

    others = "".join(f"<li>{ext(u, n)}</li>" for n, u in (
        ("unpkg", "https://unpkg.com/"),
        ("OpenStreetMap", "https://osmfoundation.org/wiki/Privacy_Policy"),
        ("Open-Meteo", "https://open-meteo.com/en/terms"),
        ("Exchange Rate API", "https://www.exchangerate-api.com")))
    legal_page("privacy/", "pv-title", "pv-desc",
               sec("pv-h1", t("pv-p1", "p")) + sec("pv-h2", t("pv-p2", "p"))
               + sec("pv-h3", t("pv-p3", "p") + f'<ul class="note-list">{others}</ul>') + sec("pv-h4", t("pv-p4", "p")))
    legal_page("terms/", "tm-title", "tm-desc",
               "".join(sec(f"tm-h{i}", t(f"tm-p{i}", "p")) for i in range(1, 5)))
    legal_page("accessibility/", "ac-title", "ac-desc",
               sec("ac-h1", '<ul class="note-list">' + "".join(t(f"ac-{i}", "li") for i in range(1, 5)) + "</ul>")
               + sec("ac-h2", '<ul class="note-list">' + "".join(t(f"ac-{i}", "li") for i in (5, 6)) + "</ul>")
               + sec("ac-h3", t("ac-p3", "p") + f'<p>{go(ISSUES, "footer-report", True)}</p>'))


def sitemap():
    links = "".join(
        f'<li class="sub"><a href="../{p}">{escape(name)}</a></li>' if name else
        f'<li><a href="../{p}" data-i18n="{"nav-home" if not p else k}">{escape(en("nav-home" if not p else k))}</a></li>'
        for p, k, name in PAGES)
    body = crumbs("sitemap/", "footer-sitemap") + page_header("footer-sitemap", "sm-desc")
    body += section(f'<ul class="source-list">{links}</ul>')
    page("sitemap/", "footer-sitemap", "sm-desc", body)


def special():
    base = SITE["base_path"]
    body = section(f'''
        <div class="text-center">{t("nf-title", "h1")}{t("nf-text", "p")}
        <p><a class="btn btn-primary" href="{base}" data-i18n="nf-home">{en("nf-home")}</a></p>
        <p><a href="{base}services/public-safety/" data-i18n="hero-hotlines">{en("hero-hotlines")}</a></p></div>''')
    write("404.html", shell("404.html", "nf-title", body, "nf-text", base=base))
    body = section(f'{t("off-title", "h1")}{t("off-text", "p")}{hotline_cards()}')
    write("offline.html", shell("offline.html", "off-title", body, "off-text", base=base))


# ---------------------------------------------------------------- data files

SEARCH = [  # id, title key, description key, category key, url, extra words
    ("911", "hl-911", "hl-911-d", "nav-safety", "services/public-safety/", "911 emergency emerhensiya tabang saklolo"),
    ("police", "hl-pnp", "safe-desc", "nav-safety", "services/public-safety/", "pnp police pulis krimen crime"),
    ("mdrrmo", "hl-mdrrmo", "safe-desc", "nav-safety", "services/public-safety/", "mdrrmo rescue disaster baha bagyo linog flood typhoon earthquake"),
    ("fire", "hl-bfp", "conf-one", "nav-safety", "services/public-safety/", "bfp fire sunog bumbero bombero"),
    ("rhu", "hl-rhu", "conf-one", "nav-safety", "services/public-safety/", "rhu health clinic doctor doktor kalusugan panglawas"),
    ("fz-new", "fz-new", "fz-new-d", "nav-business", "services/business/", "business permit mayor's permit bplo negosyo"),
    ("fz-renew", "fz-renew", "fz-renew-d", "nav-business", "services/business/", "business permit renewal bplo negosyo"),
    ("fz-bill", "fz-bill", "fz-bill-d", "nav-tax", "services/tax-payments/", "business tax buwis buhis bayad"),
    ("fz-rpt", "fz-rpt", "fz-rpt-d", "nav-tax", "services/tax-payments/", "real property tax rpt amilyar land yuta lupa"),
    ("fz-po", "fz-po", "fz-po-d", "nav-tax", "services/tax-payments/", "payment order bayad"),
    ("officials", "gov-h1", "gov-desc", "nav-government", "government/", "mayor alkalde vice mayor councilor konsehal bajao sangguniang bayan"),
    ("barangays", "brgy-h1", "brgy-desc", "nav-government", "government/barangays/", "barangay map mapa kapitan captain"),
    ("ordinances", "leg-h1", "leg-desc", "nav-government", "legislative/", "ordinance ordinansa resolution executive order"),
    ("statistics", "st-h1", "st-desc", "nav-statistics", "statistics/", "population census voters election eleksyon halalan"),
    ("budget", "bud-h1", "bud-desc", "nav-budget", "budget/", "budget badyet gaa dpwh project proyekto road kalsada dalan flood control"),
    ("contracts", "con-h", "con-desc", "nav-budget", "budget/contracts/", "dpwh contract kontrata project proyekto road kalsada dalan bridge tulay taytayan flood control building"),
    ("ranking", "cmci-h", "cmci-d", "nav-statistics", "statistics/", "competitiveness cmci dti ranking ranggo index"),
    ("places", "pl-h1", "pl-desc", "nav-places", "places/", "tourism church simbahan eskaya camp verde fiesta pista sagungan buko-buko anay hiking mountain bundok bukid"),
    ("contact", "ct-h1", "ct-desc", "nav-contact", "contact/", "contact munisipyo municipal hall"),
]


def translations():
    body = ",\n".join(f"  {lang}: " + json.dumps(STR[lang], ensure_ascii=False, indent=4)[:-1].rstrip() + "\n  }"
                      for lang in LANGS)
    write("assets/js/translations.js",
          "/* Made by scripts/build_pages.py from i18n/*.json. Edit those files, not this one. */\n"
          f"const translations = {{\n{body},\n}};\n")


def data_files():
    tri = lambda key: {lang: STR[lang].get(key, EN[key]) for lang in LANGS}
    entries = [{"id": i, "title": tri(a), "description": tri(b), "category": tri(c), "categoryId": c, "url": u,
                "keywords": words.split()} for i, a, b, c, u, words in SEARCH]
    o = D["officials"]
    council = [x for x in o["sangguniang_bayan_elected_2025"]["members"] if x["name"] != o["vice_mayor"]["name"]]
    for x, role in [(o["mayor"], "role-mayor"), (o["vice_mayor"], "role-vice")] + [(x, "gov-sb") for x in council]:
        entries.append({"id": slug(x["name"]), "title": {"en": x["name"]}, "description": tri(role),
                        "category": tri("nav-officials"), "categoryId": "nav-government",
                        "url": f'government/officials/{slug(x["name"])}/', "keywords": x["name"].lower().split()})
    for b in D["barangays"]:
        entries.append({"id": b["slug"], "title": {"en": "Barangay " + b["name"]}, "description": {},
                        "category": tri("nav-barangays"), "categoryId": "nav-barangays",
                        "url": f'government/barangays/{b["slug"]}/', "keywords": [b["name"].lower(), *b["officials"]["captain"]["name"].lower().split()]})
    write("data/search.json", json.dumps({"popular": ["business permit", "amilyar", "police", "barangay"],
                                          "entries": entries}, ensure_ascii=False, indent=1) + "\n")

    write("manifest.webmanifest", json.dumps({
        "name": "Better Duero, a community portal", "short_name": "Better Duero", "description": en("hero-sub"),
        "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#ffffff",
        "theme_color": "#0032a0", "lang": "en", "categories": ["government", "utilities"],
        "icons": [{"src": "assets/images/logo/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
        "shortcuts": [{"name": en("safe-h1"), "url": "services/public-safety/"},
                      {"name": en("svc-title"), "url": "services/"}, {"name": en("bud-title"), "url": "budget/"}],
    }, ensure_ascii=False, indent=2) + "\n")

    site_map = f'\nSitemap: {SITE["url"].rstrip("/")}/sitemap.xml\n' if SITE["url"] else ""
    write("robots.txt", f"User-agent: *\nAllow: /\n{site_map}")
    if SITE["url"]:
        urls = "".join(f'  <url><loc>{SITE["url"].rstrip("/")}/{p}</loc><lastmod>{SITE["updated"]}</lastmod></url>\n'
                       for p, *_ in PAGES)
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
              f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')

    # Offline copy: the look, the languages, and the emergency and service pages
    precache = ["./", "offline.html", "services/", "services/public-safety/", "services/business/",
                "services/tax-payments/", "contact/", "manifest.webmanifest", "data/search.json"]
    precache += [asset(f"assets/css/{c}.css") for c in ("icons", "style", "responsive", "accessibility", "footer", "duero")]
    precache.append("assets/fonts/inter-latin.woff2")
    precache += [asset(f"assets/js/{s}.js") for s in ("translations", "i18n", "main", "info-bar", "search", "weather")]
    precache += [f"assets/images/logo/{i}.svg" for i in ("mark", "mark-white", "favicon")]
    digest = hashlib.sha256()
    for p in precache:
        f = ROOT / (p + "index.html" if p.endswith("/") else p.split("?")[0])
        digest.update(f.read_bytes())
    sw = (ROOT / "scripts/sw.template.js").read_text(encoding="utf-8")
    listing = "[\n" + "".join(f"  '{'' if p == './' else p}',\n" for p in precache) + "]"
    write("sw.js", sw.replace("@@VERSION@@", digest.hexdigest()[:10]).replace("@@PRECACHE@@", listing))


def main():
    for lang in LANGS[1:]:
        extra = set(STR[lang]) - set(EN)
        assert not extra, f"{lang} has strings that English lacks: {sorted(extra)}"
    for build in (translations, home, services, government, barangays, legislative, statistics, budget, places, places_map, news, contact, faq,
                  data_sources, legal, sitemap, special, data_files):
        build()
    scripts = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "assets/js").glob("*.js") if f.name != "translations.js")
    unused = [k for k in EN if k not in USED and k not in scripts]
    print(f"{len(PAGES)} pages, 404 and offline page, {len(EN)} strings in {len(LANGS)} languages")
    if unused:
        print("Strings nothing uses:", ", ".join(unused))


if __name__ == "__main__":
    main()
