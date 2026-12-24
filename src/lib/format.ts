/**
 * Numbers, dates and addresses as the pages print them.
 * The rounding follows Python's (half to even), the rule the pages were first built with, so that
 * a figure such as 12.25% prints the same as before.
 */
import type { Source } from './types';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** 2026-12-23 as Dec 23, 2026 */
export function longDate(iso: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (!m) throw new Error(`Not a date like 2026-12-23: ${iso}`);
  return `${MONTHS[Number(m[2]) - 1]} ${Number(m[3])}, ${m[1]}`;
}

/** The "checked" date of a source, as 2026-12-23 in the data and Dec 23, 2026 on the page */
export function day(item: Pick<Source, 'label' | 'checked'>): string {
  if (!item.checked || !/^\d{4}-\d{2}-\d{2}$/.test(item.checked)) {
    throw new Error(`Source "${item.label}" needs a "checked" date like 2026-12-23`);
  }
  return longDate(item.checked);
}

/** x with d decimals, rounding an exact tie to the even digit */
export function fixed(x: number, d: number): string {
  // toFixed(100) writes the exact decimal value of the double, so a true tie can be seen
  const exact = Math.abs(x).toFixed(100);
  const [whole, frac] = exact.split('.');
  const kept = whole + frac.slice(0, d);
  const rest = frac.slice(d);
  let n = BigInt(kept);
  const half = '5'.padEnd(rest.length, '0');
  if (rest > half || (rest === half && n % 2n === 1n)) n += 1n;
  const digits = n.toString().padStart(d + 1, '0');
  const out = d ? `${digits.slice(0, -d)}.${digits.slice(-d)}` : digits;
  // Like Python, a negative number keeps its sign even when it rounds to zero (-0.0)
  return (x < 0 || Object.is(x, -0) ? '-' : '') + out;
}

/** Python's round(): to the nearest whole number, an exact half to the even one */
export function round(x: number): number {
  return Number(fixed(x, 0));
}

/** 12345 as 12,345 */
export function comma(n: number): string {
  const [whole, frac] = String(n).split('.');
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return frac ? `${grouped}.${frac}` : grouped;
}

/** 1234567 as ₱1,234,567 */
export function peso(n: number): string {
  return '₱' + comma(Number(fixed(n, 0)));
}

/** A percentage change with its sign, and a true minus sign: +2.5% or −1.0% */
export function signedPercent(x: number): string {
  const s = fixed(x, 1);
  return (s.startsWith('-') ? '\u2212' + s.slice(1) : '+' + s) + '%';
}

/** A number the shortest way, like Python's {:g}: 100.0 as 100, 87.9 as 87.9 */
export function short(x: number): string {
  return String(Number(x.toPrecision(6)));
}

export function slug(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

export function tel(number: string): string {
  return 'tel:' + number.replace(/\D/g, '');
}

/** The way from a page at this path (like government/barangays/) back to the site's root */
export function baseOf(path: string): string {
  return '../'.repeat((path.match(/\//g) ?? []).length);
}
