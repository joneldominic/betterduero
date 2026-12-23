/**
 * The steps that need the finished pages, run once Astro has written dist/:
 *
 * - sw.js, the service worker, from sw.template.js. Its precache list saves the look, the
 *   languages and the emergency and service pages for offline use, and its cache version is a
 *   hash of those files, so a visitor's saved copy is replaced when one of them changes.
 * - A line with the counts, and the strings in i18n/en.json that no page or script uses.
 */
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { AstroIntegration } from 'astro';
import { mark } from '../lib/asset';
import { EN, LANGS, fromRoot } from '../lib/data';
import { USED } from '../lib/i18n';
import { allPages } from '../lib/pages';

const CSS = ['icons', 'style', 'responsive', 'accessibility', 'footer', 'duero'];
const JS = ['translations', 'i18n', 'main', 'info-bar', 'search', 'weather'];

function writeServiceWorker(dist: string): void {
  const file = (p: string) => dist + (p.endsWith('/') ? p + 'index.html' : p.split('?')[0]);
  const versioned = (p: string) => `${p}?v=${mark(readFileSync(file(p)))}`;
  const precache = [
    './',
    'offline.html',
    'services/',
    'services/public-safety/',
    'services/business/',
    'services/tax-payments/',
    'contact/',
    'manifest.webmanifest',
    'data/search.json',
    ...CSS.map((c) => versioned(`assets/css/${c}.css`)),
    'assets/fonts/inter-latin.woff2',
    ...JS.map((s) => versioned(`assets/js/${s}.js`)),
    ...['mark', 'mark-white', 'favicon'].map((i) => `assets/images/logo/${i}.svg`),
  ];
  const digest = createHash('sha256');
  for (const p of precache) digest.update(readFileSync(file(p)));
  const listing = '[\n' + precache.map((p) => `  '${p === './' ? '' : p}',\n`).join('') + ']';
  const template = readFileSync(fromRoot('src/integrations/sw.template.js'), 'utf-8');
  writeFileSync(
    dist + 'sw.js',
    template.replace('@@VERSION@@', digest.digest('hex').slice(0, 10)).replace('@@PRECACHE@@', listing)
  );
}

/** Keys that no page asked for and that no script in public/assets/js names */
function unusedStrings(): string[] {
  const dir = fromRoot('public/assets/js');
  const scripts = readdirSync(dir)
    .filter((f) => f.endsWith('.js'))
    .map((f) => readFileSync(join(dir, f), 'utf-8'))
    .join('');
  return Object.keys(EN).filter((k) => !USED.has(k) && !scripts.includes(k));
}

export default function betterDuero(): AstroIntegration {
  return {
    name: 'better-duero',
    hooks: {
      'astro:build:done': ({ dir, logger }) => {
        writeServiceWorker(fileURLToPath(dir));
        logger.info(
          `${allPages().length} pages, 404 and offline page, ${Object.keys(EN).length} strings in ${LANGS.length} languages`
        );
        const unused = unusedStrings();
        if (unused.length) logger.warn('Strings nothing uses: ' + unused.join(', '));
      },
    },
  };
}
