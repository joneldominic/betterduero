/**
 * A stylesheet or script with a mark that changes with its content, like style.css?v=1a2b3c4d.
 * Without it, a visitor's browser can pair a new page with the old script it saved.
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fromRoot } from './data';
import { translationsJs } from './i18n';

/** Files the build makes rather than copies from public/, and their content */
const MADE: Record<string, () => string> = {
  'assets/js/translations.js': translationsJs,
};

export function mark(content: string | Uint8Array): string {
  return createHash('sha256').update(content).digest('hex').slice(0, 8);
}

const cache = new Map<string, string>();

/** path is from the site's root, like assets/css/style.css */
export function asset(path: string): string {
  let out = cache.get(path);
  if (!out) {
    const content = MADE[path] ? MADE[path]() : readFileSync(fromRoot('public/' + path));
    out = `${path}?v=${mark(content)}`;
    cache.set(path, out);
  }
  return out;
}
