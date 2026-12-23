# Better Duero

A community portal for Duero, Bohol: services, emergency numbers, officials, the 21 barangays,
statistics and the national budget lines that name Duero. In English, Filipino and Cebuano.

**This is not an official government website.** The official one is <https://duerobohol.gov.ph/>.

Built from [Better Solano](https://github.com/BetterSolano/bettersolano) by Ramon Logan Jr. and
contributors, so it shares the design of the other BetterGov-style local sites. See
[NOTICE.md](NOTICE.md) for credits and what was changed.

## Run it

You need Node.js 22.23.4 or newer for the build, and Python 3 for the checks and data tools.

```bash
npm install
npm run dev        # http://localhost:4321, reloads as you edit
```

`npm run dev` has no `sw.js`, and `offline.html` and `404.html` only exist after a build. To see
the finished site as a visitor gets it:

```bash
npm run build      # writes dist/
npm run preview    # serves dist/ at http://localhost:4321
```

`python3 serve.py` also serves `dist/`, at <http://localhost:8000>, the way the Apache host does.

## Change something

The pages are built by [Astro](https://astro.build/) from the data, the strings and the page
templates. Edit those, then build and check:

```bash
npm run build
python3 scripts/check_site.py
npm run check      # TypeScript and Astro type checks
```

| To change | Edit |
| --- | --- |
| Words on the pages | `i18n/en.json`, `i18n/fil.json`, `i18n/ceb.json` (same keys in all three) |
| Facts, numbers and their sources | `public/data/site-content.json` |
| News | `public/data/news.json`, newest first |
| Budget lines | `public/data/national-budget.json`, made by `scripts/pull_duero_budget.py` |
| One page's layout | `src/pages/`, one file per address: `src/pages/budget/index.astro` is `budget/` |
| A block that many pages share | `src/components/`, such as `Sources.astro` for the source line |
| The header, menu and footer | `src/layouts/Shell.astro`, `src/components/Nav.astro`, `src/components/Footer.astro` |
| The menu's links, hotlines in the top bar | `src/lib/site.ts` |
| Duero's own styles | `public/assets/css/duero.css` |
| Scripts that run in the browser | `public/assets/js/` |
| Web address, version, repo link | `public/data/site.json` |
| Icons | Use any [Bootstrap Icons](https://icons.getbootstrap.com/) name, build, run `scripts/build_icons.py`, then build again |
| Logo | `scripts/build_logo.py` draws the mark from the town outline in `public/data/barangay-boundaries.geojson`. Run it after the boundary changes, then build |

Everything in `public/` is copied into `dist/` as it is. The build also writes
`assets/js/translations.js`, `data/search.json`, `manifest.webmanifest`, `robots.txt`, `sw.js`
and, once there is a `url`, `sitemap.xml`. Do not edit those in `dist/`; the next build replaces
them. `src/pages/` has the endpoints and `src/integrations/better-duero.ts` writes `sw.js`.

A page shows English in its HTML. `public/assets/js/i18n.js` swaps in Filipino or Cebuano when a
visitor picks one. A string missing in Filipino or Cebuano shows in English. In a template, write
`<T k="key" />` for words that change with the language; the build stops on a key that
`i18n/en.json` lacks, and lists the strings that no page uses. Both translations are first drafts;
[docs/CEBUANO_REVIEW.md](docs/CEBUANO_REVIEW.md) lists the Cebuano strings to check first.

### Add a photo

Use your own photo, or one with a license that allows it, about 640 pixels wide.

- **Place:** put it in `public/assets/images/places/`, then add a `photo` to that place in
  `public/data/site-content.json`, like the church has, and a caption string ending in `-alt` in all
  three languages.
- **Official:** put it in `public/assets/images/officials/`, then add a `photo` with `file`,
  `credit`, `license`, `license_url` and `url` to that person.

A place or person without a photo gets a placeholder. List each photo in `NOTICE.md`.

### Refresh the budget lines

```bash
python3 scripts/pull_duero_budget.py --raw duero_budget_raw.json --out public/data/national-budget.json
npm run build
```

The DPWH contracts come from `python3 scripts/pull_dpwh_contracts.py`, which downloads about 15 MB.
The OpenStreetMap places on `map/` come from `python3 scripts/pull_osm_places.py`.

The build stops if the totals or flags no longer add up, so that a person looks at them.

## Put it online

Any static host works. Run `npm run build` and upload `dist/`.

1. Set `url` in `public/data/site.json` to the web address, for example `https://example.org`.
   This adds the canonical links and `sitemap.xml`.
2. If the site lives in a sub-folder (like `https://name.github.io/betterduero/`), set `base_path`
   to that folder, for example `/betterduero/`. Only the 404 and offline pages need it.
3. Build, then upload `dist/`.

`public/.htaccess` ends up in `dist/` and is only for Apache or LiteSpeed hosts. It forces HTTPS,
so turn HTTPS on first.

## Rules for the content

- Every fact has a source and the date it was checked.
  The date is `checked` beside each source in `public/data/site-content.json`, and the pages print it.
- If no reliable source exists, the page says "Not yet available". Never guess.
- Phone numbers show how many sources agree. One source is marked as not confirmed.
- Budget lines are budgeted amounts, not money spent. Flags stay visible and no line is removed.
- Do not add photos, seals or logos unless their license allows it.

## Known gaps

A published source for the vice mayor; the Citizen's Charter; office heads, hours and numbers;
photos of officials; ordinances and resolutions; one agreed land area; a second source for the fire
station and Rural Health Unit numbers. The site lists these on `data-sources/`.
