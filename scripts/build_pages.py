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
STR = {lang: read_json(f"i18n/{lang}.json") for lang in LANGS}
EN = STR["en"]
USED = set()
PAGES = []  # (path, title key), in the order they are built

ISSUES = SITE["repo"] + "/issues"
BUDGET_SEARCH = BUDGET["about"]["source"]
CHECKED = "Dec 23, 2026"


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


def sources(items, extra=""):
    label = "source" if len(items) == 1 else "sources"
    links = "; ".join(ext(s["url"], escape(s["label"])) for s in items)
    return (f'<p class="data-source">{icon("info-circle")} {t(label)} {links}. '
            f'{t("checked")} {CHECKED}.{extra}</p>')


def pending(title_key, text_key, tag="h2", warn=False, extra=""):
    cls = "pending-box pending-box--warn" if warn else "pending-box"
    label = "" if warn else t("pending-title", "span", "pending-label") + "\n          "
    name = "exclamation-triangle" if warn else "hourglass-split"
    return f'''<div class="{cls}">
        {icon(name)}
        <div>
          {label}{t(title_key, tag)}
          {t(text_key, "p")}{extra}
        </div>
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
    ("nav-places", "places/", []),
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


def shell(path, title_key, body, desc_key, css=(), js=(), base=None, sub_title=True):
    depth = path.count("/")
    if base is None:
        base = "../" * depth
    home = base or "./"
    bar = "\n            ".join(
        f'<a href="{tel(h["numbers"][0])}" class="hotline-item">{icon(ic)} '
        f'<span>{t(key) if key else PLAIN_LABEL[h["label"]]}: {h["numbers"][0]}</span></a>'
        for key, ic, h in HOTLINE_BAR)
    styles = "\n    ".join(
        f'<link rel="stylesheet" href="{base}assets/css/{c}.css" />'
        for c in ("style", *css, "responsive", "accessibility", "footer", "duero"))
    leaflet = "barangay-map" in js
    leaf_css = ('\n    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" '
                'integrity="sha384-sHL9NAb7lN7rfvG5lfHpm643Xkcjzp4jFvuavGOndn6pjVqS6ny56CAt3nsEVT4H" '
                'crossorigin="anonymous" />') if leaflet else ""
    leaf_js = ('\n    <script defer src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" '
               'integrity="sha384-cxOPjt7s7Iz04uaHJceBmS+qpjv2JkIHNVcuOrM+YHwZOmJGBXI00mdUXEq65HTH" '
               'crossorigin="anonymous"></script>') if leaflet else ""
    scripts = "\n    ".join(
        f'<script defer src="{base}assets/js/{s}.js"></script>'
        for s in ("translations", "i18n", "main", "info-bar", *js))
    title = en(title_key)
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
<html lang="en" data-base="{base}" data-title="{title_key}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    {title_tag}
    <meta name="description" content="{escape(en(desc_key))}" />{canon}
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{escape(full)}" />
    <meta property="og:description" content="{escape(en(desc_key))}" />
    <meta property="og:locale" content="en_PH" />
    <meta property="og:site_name" content="Better Duero" />
    <meta name="theme-color" content="#0032a0" />
    <link rel="icon" type="image/svg+xml" href="{base}assets/images/logo/favicon.svg" />
    <link rel="manifest" href="{base}manifest.webmanifest" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" />
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css" integrity="sha384-4LISF5TTJX/fLmGSxO53rV4miRxdg84mZsxmO8Rx5jGtp/LbrixFETvWa5a6sESd" crossorigin="anonymous" />{leaf_css}
    {styles}
  </head>
  <body>
    <a href="#main-content" class="skip-link" data-i18n="skip">{escape(en("skip"))}</a>

    <div class="notice-strip">
      <div class="container">
        {t("notice-text")}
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
          <a href="{home}"><img src="{base}assets/images/logo/better-duero-logo.svg" alt="Better Duero" class="logo-img" width="202" height="48" /></a>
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
    {scripts}{leaf_js}
  </body>
</html>
'''


def footer(base):
    def li(key, href):
        return f'<li><a href="{base}{href}" data-i18n="{key}">{escape(en(key))}</a></li>'

    def lx(key, href):
        return f"<li>{ext(href, t(key))}</li>"

    quick = "".join([li("nav-safety", "services/public-safety/"), li("nav-services", "services/"),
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
            <img src="{base}assets/images/logo/better-duero-logo-white.svg" alt="Better Duero" class="footer-logo" width="236" height="56" loading="lazy" />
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
            <span class="footer-copyright-license">MIT | CC BY 4.0</span>
            <span class="footer-copyright-text">{ext("https://github.com/BetterSolano/bettersolano", t("footer-credit"))}</span>
            <span class="footer-copyright-text">{ext("https://www.exchangerate-api.com", t("footer-rates"))}</span>
            <span class="footer-copyright-text">{ext("https://open-meteo.com/", t("footer-weather"))}</span>
            <span class="footer-version">{icon("boxes")} v{SITE["version"]}</span>
          </div>
        </div>
      </div>
    </footer>
'''


def crumbs(path, title_key, parents=()):
    base = "../" * path.count("/")
    mid = "".join(
        f'<span aria-hidden="true">/</span><a href="{base}{p}" data-i18n="{k}">{escape(en(k))}</a>'
        for k, p in parents)
    return f'''
      <div class="container">
        <nav class="breadcrumbs" {aria("aria-breadcrumb")}>
          <a href="{base}" data-i18n="nav-home">{escape(en("nav-home"))}</a>{mid}<span aria-hidden="true">/</span>
          <span aria-current="page" data-i18n="{title_key}">{escape(en(title_key))}</span>
        </nav>
      </div>'''


def page_header(ic, badge, h1, desc):
    return f'''
      <section class="page-header">
        <div class="container">
          <div class="page-header-content">
            <span class="page-header-badge">{icon(ic)} {t(badge)}</span>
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
    PAGES.append((path, title_key))
    write(path + "index.html", shell(path, title_key, body, desc_key, **kw))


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
    """How many budget titles name this barangay as a whole word."""
    return sum(bool(re.search(rf"\b{re.escape(name)}\b", l["title"])) for l in BUDGET["lines"])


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
              <div class="home-stat-card-icon">{icon(ic)}</div>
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
    box = f"{lng - 0.02:.4f}%2C{lat - 0.015:.4f}%2C{lng + 0.02:.4f}%2C{lat + 0.015:.4f}"
    osm = f"https://www.openstreetmap.org/export/embed.html?bbox={box}&layer=mapnik&marker={lat}%2C{lng}"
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
                <div id="map-container">
                  <iframe class="map-iframe" src="{osm}" title="{escape(en("home-map-title"))}" data-i18n-title="home-map-title" loading="lazy"></iframe>
                </div>
                <p class="map-attribution">{icon("geo-alt")} {t("home-map-cap")}</p>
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
              <h3>{escape(m["name"])}</h3>
              {t("mayor-since", "p")}
              {sources(m["sources"])}
            </div>
            <div class="home-leader-card">
              {t("role-vice", "div", "home-leader-badge")}
              {t("vice-tbc", "h3")}
              {t("vice-note", "p")}
            </div>
          </div>
        </div>
      </section>'''
    page("", "home-title", "hero-sub", body, js=("search", "weather"), sub_title=False)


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
    missing = "".join(f'<li>{icon("dash-circle")} {t(k)}</li>' for k in (
        "miss-cert", "miss-cedula", "miss-social", "miss-health", "miss-agri", "miss-infra", "miss-educ", "miss-env"))
    body = crumbs("services/", "svc-title") + page_header("grid-fill", "svc-title", "svc-h1", "svc-desc")
    body += section(f'<div class="home-services-grid">{grid}</div>', intro="svc-cats")
    body += online_section(list(FILIPIZEN))
    body += section(pending("svc-missing-h", "svc-missing-d",
                            extra=f'<ul class="pending-list">{missing}</ul>'))
    page("services/", "svc-title", "svc-desc", body)

    up = [("nav-services", "services/")]
    body = crumbs("services/business/", "biz-title", up) + page_header("shop", "biz-title", "biz-h1", "biz-desc")
    body += online_section(["fz-new", "fz-renew", "fz-bill"])
    body += section(pending("biz-pending-h", "biz-pending"))
    page("services/business/", "biz-title", "biz-desc", body)

    body = crumbs("services/tax-payments/", "tax-title", up) + page_header("cash-coin", "tax-title", "tax-h1", "tax-desc")
    body += online_section(["fz-rpt", "fz-bill", "fz-po"])
    body += section(pending("tax-pending-h", "tax-pending"))
    page("services/tax-payments/", "tax-title", "tax-desc", body)

    body = crumbs("services/public-safety/", "safe-title", up)
    body += page_header("telephone-fill", "safe-title", "safe-h1", "safe-desc")
    body += section(f'{t("safe-warn", "p")}\n        {hotline_cards()}')
    body += section(pending("safe-missing-h", "safe-missing") + "\n        " + t("safe-offline", "p", "data-source"), "section bg-alt")
    page("services/public-safety/", "safe-title", "safe-desc", body)


def government():
    o = D["officials"]
    m = o["mayor"]
    council = o["sangguniang_bayan_elected_2025"]
    members = "".join(f'''
            <li class="councilor-card"><h3>{escape(x["name"])}</h3>
              {t("role-sb", "span", "councilor-badge")}</li>''' for x in council["members"])
    vm = D["profile"]["vision_mission"]
    body = crumbs("government/", "gov-title") + page_header("building-fill", "gov-title", "gov-h1", "gov-desc")
    body += section(f'''
        <div class="grid grid-2">
          <div class="executive-card">
            <div class="executive-card-header">
              {t("role-mayor", "span", "executive-badge")}
              <h3>{escape(m["name"])}</h3>
            </div>
            <div class="executive-card-body">
              {t("mayor-note", "p")}
              {sources(m["sources"])}
            </div>
          </div>
          <div class="executive-card">
            <div class="executive-card-header">
              {t("role-vice", "span", "executive-badge")}
              {t("vice-tbc", "h3")}
            </div>
            <div class="executive-card-body">{t("vice-note", "p")}</div>
          </div>
        </div>
        <div style="margin-top: var(--spacing-md)">
        {pending("gov-conflict-h", "gov-conflict", "h3", warn=True, extra=sources([o["conflict"]["official_source"]]))}
        </div>''', "section bg-alt", "gov-exec")
    body += section(f'''
        <ul class="grid grid-3">{members}
        </ul>
        {t("gov-exoff", "p")}
        {sources(council["sources"])}''', intro="gov-sb", intro_sub="gov-sb-d")
    body += section(pending("gov-offices", "gov-offices-d"), "section bg-alt")
    body += section(f'''
        <div class="grid grid-2">
          <div>{t("gov-vision", "h3")}<p lang="en">{escape(vm["vision"])}</p></div>
          <div>{t("gov-mission", "h3")}<p lang="en">{escape(vm["mission"])}</p></div>
        </div>
        {sources(vm["sources"])}''', intro="gov-vm-h", intro_sub="gov-vm-d")
    page("government/", "gov-title", "gov-desc", body)

    tiles = ""
    for b in D["barangays"]:
        n = barangay_lines(b["name"])
        pills = t("brgy-" + b["type"], "span", "pill") + (t("brgy-poblacion", "span", "pill") if b["poblacion"] else "")
        lines = (f'<p>{t("brgy-lines")} <a href="../../budget/?q={b["name"].replace(" ", "+")}" '
                 f'aria-label="{n}, {b["name"]}">{n}</a></p>') if n else ""
        tiles += f'''
            <li class="barangay-tile" id="brgy-{b["psgc"]}" tabindex="-1">
              <h3>{b["name"]}</h3>
              {pills}
              <p><strong>{b["population_2024"]:,}</strong> {t("brgy-2024")}</p>
              <p class="muted">{b["population_2020"]:,} {t("brgy-2020")}</p>
              {lines}
            </li>'''
    bo = D["barangay_officials"]
    geo_src = [{"label": "philippines-psgc-shapefiles", "url": "https://github.com/faeldon/philippines-psgc-shapefiles"}]
    body = crumbs("government/barangays/", "brgy-title", [("nav-government", "government/")])
    body += page_header("geo-alt-fill", "brgy-title", "brgy-h1", "brgy-desc")
    body += section(f'''
        <div id="barangay-map" class="barangay-map" role="region" {aria("brgy-map-aria")}>{t("brgy-map-off", "p")}</div>
        {t("brgy-map-src", "p", "data-source")}
        {sources(geo_src)}''', intro="brgy-map")
    body += section(f'''
        <ul class="barangay-grid">{tiles}
        </ul>
        {sources(D["barangays_sources"])}''', "section bg-alt", "brgy-list")
    body += section(pending("brgy-off-h", "brgy-off", extra=(
        f'<p>{ext(bo["where_to_look"]["url"], t("brgy-off-link"))}</p>' + sources([bo["term_source"]]))))
    page("government/barangays/", "brgy-title", "brgy-desc", body, js=("barangay-map",))


def legislative():
    pages = [("leg-ord", "file-earmark-text"), ("leg-res", "file-earmark-check"),
             ("leg-eo", "file-earmark-ruled"), ("leg-bids", "megaphone")]
    cards = "".join(f'''
          <div class="service-item-card">
            {t("pending-title", "span", "pending-label")}
            <h2 class="service-item-title">{icon(ic)} {t(k)}</h2>
          </div>''' for k, ic in pages)
    body = crumbs("legislative/", "leg-title", [("nav-government", "government/")])
    body += page_header("journal-text", "leg-title", "leg-h1", "leg-desc")
    site = [{"label": "duerobohol.gov.ph", "url": SITE["official_site"]}]
    body += section(f'''{t("leg-empty", "p")}
        <div class="grid grid-2">{cards}
        </div>
        {sources(site)}''')
    body += section(f'{t("leg-foi", "p")}<p>{ext(ISSUES, t("footer-report"))} | {ext("https://www.foi.gov.ph/", t("footer-foi"))}</p>',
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
        rank = f' data-rank="{i}"' if i <= 3 else ""
        return (f'<div class="barangay-row"{rank}><span class="rank">#{i}</span><span class="name">{b["name"]}</span>'
                f'<div class="bar-wrap"><div class="bar" style="width: {w}%"></div></div>'
                f'<span class="pop">{b["population_2024"]:,}</span></div>')

    rows = [row(i, b) for i, b in enumerate(ranked, 1)]

    def metric(ic, value, label, src):
        return f'''
            <div class="metric-card">
              <div class="metric-icon">{icon(ic)}</div>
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

    def head(tag_icon, tag, h2, sub):
        return (f'<div class="section-header-minimal"><span class="section-tag">{icon(tag_icon)} {t(tag)}</span>'
                f'{t(h2, "h2")}{t(sub, "p")}</div>')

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

    pop_src = p["population_2024"]["sources"] + p["population_2020"]["sources"]
    body = crumbs("statistics/", "st-title")
    body += f'''
      <section class="stats-hero"><div class="container"><div class="stats-hero-content">
        <span class="stats-hero-badge">{icon("bar-chart-fill")} {t("st-title")}</span>
        {t("st-h1", "h1")}{t("st-desc", "p")}
      </div></div></section>
      <section class="stats-metrics"><div class="container"><div class="metrics-grid">{metrics}
      </div></div></section>
      <section class="stats-section stats-trends"><div class="container">
        {head("graph-up", "st-growth-tag", "st-growth", "st-growth-d")}
        <div class="trends-summary">{trend}</div>
        {sources(pop_src)}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("pie-chart-fill", "st-dist-tag", "st-dist", "stat-pop-src")}
        <div class="distribution-list">{"".join(rows[:10])}
          <details class="more-barangays"><summary>{t("st-more")}</summary>{"".join(rows[10:])}</details>
        </div>
        {sources(p["population_2024"]["sources"])}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("rulers", "st-land-tag", "st-land", "st-land-d")}
        <div class="table-responsive"><table class="data-table">
          {t("st-land", "caption", "sr-only")}
          <thead><tr><th scope="col">{t("st-area-col")}</th><th scope="col">{t("st-source-col")}</th></tr></thead>
          <tbody>{land}</tbody></table></div>
        {sources([c["source"] for c in p["land_area_km2"]["candidates"]])}
      </div></section>
      <section class="stats-section"><div class="container">
        {head("check2-square", "st-elec-tag", "st-elec", "st-elec-d")}
        <div class="stack">
          <div>{t("st-for-mayor", "h3")}{votes("st-for-mayor", e["mayor"])}</div>
          <div>{t("st-for-vice", "h3")}{votes("st-for-vice", e["vice_mayor"])}</div>
          <div>{t("st-for-sb", "h3")}{votes("st-for-sb", D["officials"]["sangguniang_bayan_elected_2025"]["members"])}</div>
        </div>
        {sources(e["sources"])}
      </div></section>'''
    page("statistics/", "st-title", "st-desc", body, css=("statistics",))


def group_of(line):
    codes = {f["code"] for f in line["flags"]}
    if "likely_other_town" in codes:
        return "pilar"
    return "shared" if "shared_with_other_town" in codes else "counted"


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

    group_tag = {"counted": ("bud-counted", ""), "shared": ("bud-shared", " tag-group--out"),
                 "pilar": ("bud-pilar", " tag-group--out")}
    # Newest budget year first, then the largest amount
    def order(l):
        got = {y: n for y, n in l["amounts_php"].items() if n}
        return (-int(max(got)), -max(got.values()), l["title"])

    cards = ""
    for l in sorted(lines, key=order):
        got = [(y, n) for y, n in sorted(l["amounts_php"].items(), reverse=True) if n]
        key, cls = group_tag[group_of(l)]
        flags = ""
        if l["flags"]:
            keys = [f'flag-{f["code"]}' + (f'-{l["records_merged"]}' if f["code"] == "several_records_merged" else "")
                    for f in l["flags"]]
            for k, f in zip(keys, l["flags"]):
                assert EN[k] == f["reason"], k
            items = "".join(t(k, "li") for k in keys)
            flags = f'''
            <div class="budget-flags"><h4>{icon("flag-fill")} {t("bud-check")}</h4><ul>{items}</ul></div>'''
        year_tags = "".join(f'<span class="infra-tag-year">{y}</span>' for y, _ in got)
        amounts = "".join(f'<span class="infra-detail-value">{y}: {peso(n)}</span>' for y, n in got)
        cards += f'''
          <article class="infra-project-v5 budget-line" data-years="{" ".join(y for y, _ in got)}" data-flagged="{"yes" if l["flags"] else "no"}">
            <div class="infra-project-main">
              <div class="infra-project-tags">{year_tags}{t(key, "span", "tag-group" + cls)}</div>
              <h3 lang="en">{escape(l["title"])}</h3>
            </div>
            <div class="infra-project-details"><div class="infra-detail-row">
              <div class="infra-detail-col">{t("bud-agency", "span", "infra-detail-label")}<span class="infra-detail-value">{escape(l["department"])}</span></div>
              <div class="infra-detail-col infra-detail-cost">{t("bud-amount", "span", "infra-detail-label")}{amounts}</div>
            </div></div>{flags}
          </article>'''
    dis = BUDGET["about"]["disclaimer"]
    fd = D["full_disclosure"]
    year_opts = "".join(f'<option value="{y}">{y}</option>' for y in reversed(years))
    body = crumbs("budget/", "bud-title") + f'''
      <section class="trans-hero-v2"><div class="container"><div class="trans-hero-content-v2">
        <span class="trans-hero-badge-v2">{icon("shield-check")} {t("bud-badge")}</span>
        {t("bud-h1", "h1")}{t("bud-desc", "p")}
      </div></div></section>'''
    body += section(f'''
        <ul class="note-list">{t("bud-read-1", "li")}{t("bud-read-2", "li")}{t("bud-read-3", "li")}</ul>
        <div class="pending-box pending-box--warn" style="margin-top: var(--spacing-md)">{icon("info-circle")}
          <div>{t("bud-api-h", "h3")}
            <p lang="en"><strong>{escape(dis["title"])}</strong> {escape(dis["text"])}</p>
            <p>{ext(dis["url"], t("bud-api-link"))}</p></div></div>''', intro="bud-read-h")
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
        {sources([{"label": "BetterGov.ph, CC BY 4.0", "url": BUDGET_SEARCH}], " " + f'<a href="../data/national-budget.json" download data-i18n="bud-data-link">{escape(en("bud-data-link"))}</a>')}
      </div></section>'''
    body += section(f'''{t("bud-fdp", "p")}
        <p>{ext(fd["url"], t("bud-fdp-link"))}</p>''', "section bg-alt", "bud-fdp-h")
    page("budget/", "bud-title", "bud-desc", body, css=("transparency-v2",), js=("budget",))


PLACES = {"Immaculate Conception Church": "pl-church", "Lord of Pardon Hill": "pl-hill", "Camp Verde": "pl-camp",
          "Eskaya community": "pl-eskaya", "Anibongan Massacre site": "pl-anib"}


def places():
    cards = ""
    for s in D["tourist_spots"]:
        k = PLACES[s["name"]]
        where = f'<span class="pill">{s["barangay"]}</span>' if s["barangay"] else ""
        unconf = t("pl-unconf", "p", "data-source") if s.get("barangay_source") else ""
        cards += f'''
          <div class="service-item-card">
            <h3 class="service-item-title">{icon("geo-alt-fill")} {t(k)}</h3>
            {where}{t(k + "-d", "p")}{unconf}
            {sources(s["sources"])}
          </div>'''
    f = D["fiesta"]
    body = crumbs("places/", "pl-title") + page_header("signpost-2-fill", "pl-title", "pl-h1", "pl-desc")
    body += section(f'''{pending("pl-note-h", "pl-note", warn=True)}
        <div class="grid grid-2" style="margin-top: var(--spacing-md)">{cards}
        </div>''')
    body += section(f'''
        <div class="grid grid-2">
          <div class="service-item-card"><h3 class="service-item-title">{icon("calendar-heart")} {t("pl-fiesta-h")}</h3>
            {t("pl-fiesta-d", "p")}{sources(f["sources"])}</div>
          <div class="service-item-card"><h3 class="service-item-title">{icon("music-note-beamed")} {t("pl-pasalamat")}</h3>
            {t("pl-pasalamat-d", "p")}{sources([f["also"]["source"]])}</div>
        </div>''', "section bg-alt", "pl-fiesta")
    page("places/", "pl-title", "pl-desc", body)


def contact():
    c = D["profile"]["municipal_hall_coordinates"]
    pin = f'https://www.openstreetmap.org/?mlat={c["lat"]}&mlon={c["lng"]}#map=17/{c["lat"]}/{c["lng"]}'
    body = crumbs("contact/", "ct-title") + page_header("envelope-fill", "ct-title", "ct-h1", "ct-desc")
    body += section(hotline_cards("h3"), intro="safe-h1", intro_sub="safe-desc")
    body += section(pending("ct-hall-h", "ct-hall", extra=(
        f'<p>{ext(c["sources"][0]["url"], t("ct-hall-link"))} | {ext(pin, t("ct-hall-map"))}</p>')), "section bg-alt")
    body += section(f'''{t("ct-site", "p")}
        <p>{ext(ISSUES, t("footer-report"), "btn btn-primary")}</p>
        {t("ct-site-warn", "p")}''', intro="ct-site-h")
    page("contact/", "ct-title", "ct-desc", body)


def faq():
    items = "".join(f'''
          <details class="faq-accordion">{t(f"faq-q{i}", "summary")}
            <div class="faq-answer">{t(f"faq-a{i}", "p")}</div></details>''' for i in range(1, 7))
    body = crumbs("faq/", "faq-title") + page_header("question-circle-fill", "faq-title", "faq-title", "faq-desc")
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
    src = "".join(f'<li>{ext(s["url"], escape(s["label"]))}</li>' for s in all_sources())
    src += f'<li>{ext(BUDGET_SEARCH, "BetterGov.ph budget search, GAA 2020 to 2026")}</li>'
    missing = "".join(t(f"ds-open-{i}", "li") for i in range(1, 10))
    credits = "".join(t(f"ds-credit-{i}", "li") for i in range(1, 5))
    body = crumbs("data-sources/", "ds-title") + page_header("database-fill", "footer-project", "ds-title", "ds-desc")
    body += section(f'<ul class="note-list">{missing}</ul>', "section bg-alt", "ds-open-h")
    body += section(f'<ul class="source-list">{src}</ul>', intro="ds-sources-h", intro_sub="ds-sources-d")
    body += section(f'<ul class="note-list">{credits}</ul>', "section bg-alt", "ds-credit-h")
    body += section(t("ds-lang", "p"), intro="ds-lang-h")
    page("data-sources/", "ds-title", "ds-desc", body)


def legal():
    def sec(h, inner):
        return f'\n            <section class="legal-section">{t(h, "h2")}{inner}</section>'

    def legal_page(path, title, desc, ic, inner):
        body = crumbs(path, title) + f'''
      <section class="legal-hero"><div class="container"><div class="legal-hero-content">
        <span class="legal-hero-badge">{icon(ic)} {t("footer-project")}</span>
        {t(title, "h1")}{t(desc, "p")}
      </div></div></section>
      <section class="legal-content"><div class="container"><article class="legal-article">{inner}
      </article></div></section>'''
        page(path, title, desc, body, css=("legal",))

    others = "".join(f"<li>{ext(u, n)}</li>" for n, u in (
        ("Google Fonts", "https://policies.google.com/privacy"),
        ("jsDelivr", "https://www.jsdelivr.com/terms/privacy-policy-jsdelivr-net"),
        ("unpkg", "https://unpkg.com/"),
        ("OpenStreetMap", "https://osmfoundation.org/wiki/Privacy_Policy"),
        ("Open-Meteo", "https://open-meteo.com/en/terms"),
        ("Exchange Rate API", "https://www.exchangerate-api.com")))
    legal_page("privacy/", "pv-title", "pv-desc", "shield-lock",
               sec("pv-h1", t("pv-p1", "p")) + sec("pv-h2", t("pv-p2", "p"))
               + sec("pv-h3", t("pv-p3", "p") + f'<ul class="note-list">{others}</ul>') + sec("pv-h4", t("pv-p4", "p")))
    legal_page("terms/", "tm-title", "tm-desc", "file-text",
               "".join(sec(f"tm-h{i}", t(f"tm-p{i}", "p")) for i in range(1, 5)))
    legal_page("accessibility/", "ac-title", "ac-desc", "universal-access",
               sec("ac-h1", '<ul class="note-list">' + "".join(t(f"ac-{i}", "li") for i in range(1, 5)) + "</ul>")
               + sec("ac-h2", '<ul class="note-list">' + "".join(t(f"ac-{i}", "li") for i in (5, 6)) + "</ul>")
               + sec("ac-h3", t("ac-p3", "p") + f'<p>{ext(ISSUES, t("footer-report"))}</p>'))


def sitemap():
    links = "".join(
        f'<li><a href="../{p}" data-i18n="{"nav-home" if not p else k}">{escape(en("nav-home" if not p else k))}</a></li>'
        for p, k in PAGES)
    body = crumbs("sitemap/", "footer-sitemap") + page_header("diagram-3-fill", "footer-project", "footer-sitemap", "sm-desc")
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
    ("places", "pl-h1", "pl-desc", "nav-places", "places/", "tourism church simbahan eskaya camp verde fiesta pista"),
    ("contact", "ct-h1", "ct-desc", "nav-contact", "contact/", "contact munisipyo municipal hall"),
]


def data_files():
    tri = lambda key: {lang: STR[lang].get(key, EN[key]) for lang in LANGS}
    entries = [{"id": i, "title": tri(a), "description": tri(b), "category": tri(c), "categoryId": c, "url": u,
                "keywords": words.split()} for i, a, b, c, u, words in SEARCH]
    for b in D["barangays"]:
        entries.append({"id": b["slug"], "title": {"en": "Barangay " + b["name"]}, "description": {},
                        "category": tri("nav-barangays"), "categoryId": "nav-barangays",
                        "url": f'government/barangays/#brgy-{b["psgc"]}', "keywords": [b["name"].lower()]})
    write("data/search.json", json.dumps({"popular": ["business permit", "amilyar", "police", "barangay"],
                                          "entries": entries}, ensure_ascii=False, indent=1) + "\n")

    body = ",\n".join(f"  {lang}: " + json.dumps(STR[lang], ensure_ascii=False, indent=4)[:-1].rstrip() + "\n  }"
                      for lang in LANGS)
    write("assets/js/translations.js",
          "/* Made by scripts/build_pages.py from i18n/*.json. Edit those files, not this one. */\n"
          f"const translations = {{\n{body},\n}};\n")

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
                       for p, _ in PAGES)
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
              f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')

    # Offline copy: the look, the languages, and the emergency and service pages
    precache = ["./", "offline.html", "services/", "services/public-safety/", "services/business/",
                "services/tax-payments/", "contact/", "manifest.webmanifest", "data/search.json"]
    precache += [f"assets/css/{c}.css" for c in ("style", "responsive", "accessibility", "footer", "duero")]
    precache += [f"assets/js/{s}.js" for s in ("translations", "i18n", "main", "info-bar", "search", "weather")]
    precache += [f"assets/images/logo/{i}.svg" for i in ("better-duero-logo", "better-duero-logo-white", "favicon")]
    digest = hashlib.sha256()
    for p in precache:
        f = ROOT / (p + "index.html" if p.endswith("/") else p)
        digest.update(f.read_bytes())
    sw = (ROOT / "scripts/sw.template.js").read_text(encoding="utf-8")
    listing = "[\n" + "".join(f"  '{'' if p == './' else p}',\n" for p in precache) + "]"
    write("sw.js", sw.replace("@@VERSION@@", digest.hexdigest()[:10]).replace("@@PRECACHE@@", listing))


def main():
    for lang in LANGS[1:]:
        extra = set(STR[lang]) - set(EN)
        assert not extra, f"{lang} has strings that English lacks: {sorted(extra)}"
    for build in (home, services, government, legislative, statistics, budget, places, contact, faq,
                  data_sources, legal, sitemap, special, data_files):
        build()
    scripts = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "assets/js").glob("*.js") if f.name != "translations.js")
    unused = [k for k in EN if k not in USED and k not in scripts]
    print(f"{len(PAGES)} pages, 404 and offline page, {len(EN)} strings in {len(LANGS)} languages")
    if unused:
        print("Strings nothing uses:", ", ".join(unused))


if __name__ == "__main__":
    main()
