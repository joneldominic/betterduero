/**
 * The site's data, read once at build time.
 *
 * The facts live in public/data/ (served as they are, because the maps and the search read some of
 * them in the browser) and the words in i18n/. Edit those files, not the pages.
 */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type {
  Budget,
  Contracts,
  NewsItem,
  OsmPlace,
  Site,
  SiteContent,
  Source,
  Strings,
} from './types';

/** The repository. Commands run from here (npm run build). */
export const ROOT = process.cwd();

export function fromRoot(path: string): string {
  return resolve(ROOT, path);
}

export function readJson<T>(path: string): T {
  return JSON.parse(readFileSync(fromRoot(path), 'utf-8')) as T;
}

export function assert(ok: unknown, message: string): asserts ok {
  if (!ok) throw new Error(`Better Duero build check failed: ${message}`);
}

export const LANGS = ['en', 'fil', 'ceb'] as const;
export type Lang = (typeof LANGS)[number];

export const SITE = readJson<Site>('public/data/site.json');
export const D = readJson<SiteContent>('public/data/site-content.json');
export const BUDGET = readJson<Budget>('public/data/national-budget.json');
export const CONTRACTS = readJson<Contracts>('public/data/dpwh-contracts.json');
/** Newest first */
export const NEWS = readJson<{ items: NewsItem[] }>('public/data/news.json').items;
/** Made by scripts/pull_osm_places.py */
export const OSM = readJson<{ about: { source: Source }; places: OsmPlace[] }>(
  'public/data/osm-places.json'
);

/** The land area of each barangay in km², by PSGC code, from the boundary file */
export const AREA: Record<string, number> = Object.fromEntries(
  readJson<{ features: { properties: { psgc: string; area_km2: number } }[] }>(
    'public/data/barangay-boundaries.geojson'
  ).features.map((f) => [f.properties.psgc, f.properties.area_km2])
);

export const STR = Object.fromEntries(
  LANGS.map((lang) => [lang, readJson<Strings>(`i18n/${lang}.json`)])
) as Record<Lang, Strings>;
export const EN = STR.en;

for (const lang of LANGS.slice(1)) {
  const extra = Object.keys(STR[lang]).filter((k) => !(k in EN));
  assert(!extra.length, `${lang} has strings that English lacks: ${extra.sort().join(', ')}`);
}

export const ISSUES = SITE.repo + '/issues';
export const BUDGET_SEARCH = BUDGET.about.source;

/** When the budget lines were read, in Philippine time: the time as written (in UTC) plus 8 hours */
const wallClock = BUDGET.about.retrieved_at.replace(/(Z|[+-]\d\d:?\d\d)$/, '');
export const BUDGET_DAY = new Date(Date.parse(wallClock + 'Z') + 8 * 3600 * 1000)
  .toISOString()
  .slice(0, 10);

export const BUDGET_SOURCE: Source[] = [
  { label: 'BetterGov.ph, CC BY 4.0', url: BUDGET_SEARCH, checked: BUDGET_DAY },
];
