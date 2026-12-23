/**
 * Words on the pages. Each page holds the English with a data-i18n="key" attribute, and
 * public/assets/js/i18n.js swaps in Filipino or Cebuano from translations.js in the browser.
 */
import { EN, LANGS, STR } from './data';

/**
 * Every key a page asked for, so the build can list strings that nothing uses.
 * Kept on globalThis because Astro loads this module more than once in a build (for the pages
 * and for the integration that prints the list), and both must see the same set.
 */
const store = globalThis as typeof globalThis & { __betterDueroUsed?: Set<string> };
export const USED: Set<string> = (store.__betterDueroUsed ??= new Set());

/** The English for a key. Stops the build for a key that i18n/en.json lacks. */
export function en(key: string): string {
  const text = EN[key];
  if (text === undefined) throw new Error(`No English string "${key}" in i18n/en.json`);
  USED.add(key);
  return text;
}

/** An aria-label that changes with the language: spread it on an element, {...aria('key')} */
export function aria(key: string): { 'aria-label': string; 'data-i18n-aria': string } {
  return { 'aria-label': en(key), 'data-i18n-aria': key };
}

/** The text of public/assets/js/translations.js, served by src/pages/assets/js/translations.js.ts */
export function translationsJs(): string {
  const body = LANGS.map(
    (lang) => `  ${lang}: ` + JSON.stringify(STR[lang], null, 4).slice(0, -1).trimEnd() + '\n  }'
  ).join(',\n');
  return (
    '/* Made by the build (src/lib/i18n.ts) from i18n/*.json. Edit those files, not this one. */\n' +
    `const translations = {\n${body},\n};\n`
  );
}
