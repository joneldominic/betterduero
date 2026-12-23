# Better Duero

A community portal for Duero, Bohol: services, emergency numbers, officials, the 21 barangays,
statistics and the national budget lines that name Duero. In English, Filipino and Cebuano.

**This is not an official government website.** The official one is <https://duerobohol.gov.ph/>.

Built from [Better Solano](https://github.com/BetterSolano/bettersolano) by Ramon Logan Jr. and
contributors, so it shares the design of the other BetterGov-style local sites. See
[NOTICE.md](NOTICE.md) for credits and what was changed.

## Run it

You need Python 3 and nothing else. There are no packages to install.

```bash
python3 serve.py
```

Then open <http://localhost:8000>.

## Change something

The HTML pages are made by a script. Edit the text or data, then build and check:

```bash
python3 scripts/build_pages.py
python3 scripts/check_site.py
```

| To change | Edit |
| --- | --- |
| Words on the pages | `i18n/en.json`, `i18n/fil.json`, `i18n/ceb.json` (same keys in all three) |
| Facts, numbers and their sources | `data/site-content.json` |
| Budget lines | `data/national-budget.json`, made by `scripts/pull_duero_budget.py` |
| Page layout | `scripts/build_pages.py` |
| Duero's own styles | `assets/css/duero.css` |
| Web address, version, repo link | `data/site.json` |
| Icons | Use any [Bootstrap Icons](https://icons.getbootstrap.com/) name, build, run `scripts/build_icons.py`, then build again |
| Logo | `scripts/build_logo.py` draws the mark from the town outline in `data/barangay-boundaries.geojson`. Run it after the boundary changes, then build |

A string missing in Filipino or Cebuano shows in English. Both translations are first drafts;
[docs/CEBUANO_REVIEW.md](docs/CEBUANO_REVIEW.md) lists the Cebuano strings to check first.

### Add a photo

Use your own photo, or one with a license that allows it, about 640 pixels wide.

- **Place:** put it in `assets/images/places/`, then add a `photo` to that place in `data/site-content.json`,
  like the church has, and a caption string ending in `-alt` in all three languages.
- **Official:** put it in `assets/images/officials/`, then add a `photo` with `file`, `credit`, `license`,
  `license_url` and `url` to that person.

A place or person without a photo gets a placeholder. List each photo in `NOTICE.md`.

### Refresh the budget lines

```bash
python3 scripts/pull_duero_budget.py --raw duero_budget_raw.json --out data/national-budget.json
python3 scripts/build_pages.py
```

The DPWH contracts come from `python3 scripts/pull_dpwh_contracts.py`, which downloads about 15 MB.

The build stops if the totals or flags no longer add up, so that a person looks at them.

## Put it online

Any static host works. Serve the folder as it is; there is no build step on the host.

1. Set `url` in `data/site.json` to the web address, for example `https://example.org`. This adds
   the canonical links and `sitemap.xml`.
2. If the site lives in a sub-folder (like `https://name.github.io/betterduero/`), set `base_path`
   to that folder, for example `/betterduero/`. Only the 404 and offline pages need it.
3. Run `python3 scripts/build_pages.py`, then commit.

`.htaccess` is only for Apache or LiteSpeed hosts. It forces HTTPS, so turn HTTPS on first.

## Rules for the content

- Every fact has a source and the date it was checked.
  The date is `checked` beside each source in `data/site-content.json`, and the pages print it.
- If no reliable source exists, the page says "Not yet available". Never guess.
- Phone numbers show how many sources agree. One source is marked as not confirmed.
- Budget lines are budgeted amounts, not money spent. Flags stay visible and no line is removed.
- Do not add photos, seals or logos unless their license allows it.

## Known gaps

A published source for the vice mayor; the Citizen's Charter; office heads, hours and numbers;
photos of officials; ordinances and resolutions; one agreed land area; a second source for the fire
station and Rural Health Unit numbers. The site lists these on `data-sources/`.
