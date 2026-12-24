/** Lists and lookups that several pages share: the menu, the hotlines, online services, places. */
import { readFileSync } from 'node:fs';
import { D, assert, fromRoot } from './data';
import { round } from './format';
import type { Hotline } from './types';

/** The main menu: string key, path, and the links in its dropdown */
export const NAV: [string, string, [string, string][]][] = [
  ['nav-home', '', []],
  [
    'nav-services',
    'services/',
    [
      ['home-services-all', 'services/'],
      ['nav-business', 'services/business/'],
      ['nav-tax', 'services/tax-payments/'],
      ['nav-safety', 'services/public-safety/'],
    ],
  ],
  [
    'nav-government',
    'government/',
    [
      ['nav-officials', 'government/'],
      ['nav-barangays', 'government/barangays/'],
      ['nav-legislative', 'legislative/'],
    ],
  ],
  ['nav-statistics', 'statistics/', []],
  ['nav-budget', 'budget/', []],
  [
    'nav-places',
    'places/',
    [
      ['pl-title', 'places/'],
      ['mp-title', 'map/'],
    ],
  ],
  ['nav-contact', 'contact/', []],
];

export function hotline(label: string): Hotline {
  const h = D.hotlines.find((x) => x.label.startsWith(label));
  assert(h, `no hotline whose label starts with "${label}"`);
  return h;
}

/**
 * Every page shows this bar with no room for a note, so only numbers that are national or that
 * two sources agree on belong here. The others stay on the emergency and contact pages.
 * String key (or none, for a label no language changes), icon, hotline.
 */
export const HOTLINE_BAR: [string | null, string, Hotline][] = [
  ['hot-emergency', 'telephone-fill', hotline('National')],
  ['hot-police', 'shield-fill', hotline('Duero Municipal Police')],
  [null, 'exclamation-triangle-fill', hotline('MDRRMO')],
];
export const PLAIN_LABEL: Record<string, string> = { 'MDRRMO Duero (disaster and rescue)': 'MDRRMO' };
assert(
  HOTLINE_BAR.every(([, , h]) => h.confidence !== 'one_source'),
  'a number with one source is in the hotline bar'
);

/** The hotline cards: string key, icon, key of a short description, start of the label in the data */
export const HL: [string, string, string | null, string][] = [
  ['hl-911', 'telephone-fill', 'hl-911-d', 'National'],
  ['hl-pnp', 'shield-fill', null, 'Duero Municipal Police'],
  ['hl-mdrrmo', 'exclamation-triangle-fill', null, 'MDRRMO'],
  ['hl-bfp', 'fire', null, 'Duero Fire'],
  ['hl-rhu', 'heart-pulse-fill', null, 'Rural Health'],
  ['hl-8888', 'megaphone-fill', 'hl-8888-d', 'Citizens'],
];

/** How sure a number is: string key and the end of its class name */
export const CONF: Record<Hotline['confidence'], [string, 'info' | 'caution']> = {
  two_sources: ['conf-two', 'info'],
  one_source: ['conf-one', 'caution'],
  national: ['conf-national', 'info'],
};

/** The town's Filipizen services: string key, icon, and the name in the data */
export const FILIPIZEN: Record<string, [string, string]> = {
  'fz-bill': ['receipt', 'Business tax billing and payment'],
  'fz-rpt': ['house-door', 'Real property tax billing and payment'],
  'fz-po': ['card-checklist', 'Payment order billing'],
  'fz-new': ['plus-circle', 'New business application'],
  'fz-renew': ['arrow-repeat', 'Business renewal'],
};

export function fzUrl(key: string): string {
  const s = D.online_services.find((x) => x.name === FILIPIZEN[key][1]);
  assert(s, `no online service named "${FILIPIZEN[key][1]}"`);
  return s.url;
}

/** The string key of each place in data/site-content.json's tourist_spots */
export const PLACES: Record<string, string> = {
  'Immaculate Conception Church': 'pl-church',
  'Lord of Pardon Hill': 'pl-hill',
  'Camp Verde': 'pl-camp',
  'Eskaya community': 'pl-eskaya',
  'Anibongan Massacre site': 'pl-anib',
  'Mt. Sagungan': 'pl-sagungan',
};

/** The map explorer's groups, in order, with the color of their pins (places-map.js reads data-color) */
export const MAP_GROUPS: [string, string, string][] = [
  // [group, pin colour, icon]. "church" is drawn in duero.css: Bootstrap Icons has none.
  ['gov', '#0032a0', 'bank'],
  ['barangay', '#0e7490', 'house-door-fill'],
  ['health', '#15803d', 'heart-pulse-fill'],
  ['school', '#b45309', 'mortarboard-fill'],
  ['church', '#7c3aed', 'church'],
  ['landmark', '#be123c', 'flag-fill'],
];

/** The mark's shape, from the viewBox that scripts/build_logo.py wrote, so the page saves its space */
export const MARK_SIZE: [number, number] = (() => {
  const svg = readFileSync(fromRoot('public/assets/images/logo/mark.svg'), 'utf-8');
  const m = /viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"/.exec(svg);
  assert(m, 'mark.svg has no viewBox');
  return [round(Number(m[1])), round(Number(m[2]))];
})();

/** Requirements, fees, processing time and office: what every service needs */
export const SERVICE_KEYS = ['svc-req', 'svc-fee', 'svc-time', 'svc-office'];

/** A group of blanks (components/BlankGroups.astro) */
export interface BlankGroup {
  /** The key of the heading */
  k?: string;
  /** Or the heading's text, in English */
  text?: string;
  keys: string[];
}
