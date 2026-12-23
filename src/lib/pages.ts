/**
 * Every page of the site, in the order the sitemap lists them. The sitemap page and sitemap.xml
 * read this list, so a new page goes here as well as in src/pages/.
 */
import { BUDGET, D } from './data';
import { budgetSlug, sortedLines } from './budget';
import { slug } from './format';

export interface PageEntry {
  /** From the site's root, with a trailing slash: government/barangays/ */
  path: string;
  /** The string key of the title, or null for a page named after a person, place or line */
  titleKey: string | null;
  /** The title of a page without a key */
  name?: string;
}

/** The elected officials with a page: the mayor, then the 2025 council in vote order (the vice mayor among them) */
export function officialPages(): PageEntry[] {
  const o = D.officials;
  const names = [o.mayor.name, ...o.sangguniang_bayan_elected_2025.members.map((x) => x.name)];
  return names.map((name) => ({ path: `government/officials/${slug(name)}/`, titleKey: null, name }));
}

export function allPages(): PageEntry[] {
  const p = (path: string, titleKey: string): PageEntry => ({ path, titleKey });
  return [
    p('', 'home-title'),
    p('services/', 'svc-title'),
    p('services/business/', 'biz-title'),
    p('services/tax-payments/', 'tax-title'),
    p('services/public-safety/', 'safe-title'),
    p('government/', 'gov-title'),
    ...officialPages(),
    p('government/barangays/', 'brgy-title'),
    ...D.barangays.map((b) => ({
      path: `government/barangays/${b.slug}/`,
      titleKey: null,
      name: 'Barangay ' + b.name,
    })),
    p('legislative/', 'leg-title'),
    p('statistics/', 'st-title'),
    p('budget/', 'bud-title'),
    p('budget/contracts/', 'con-h'),
    ...sortedLines(BUDGET.lines).map((l) => ({ path: `budget/${budgetSlug(l)}/`, titleKey: null, name: l.title })),
    p('places/', 'pl-title'),
    p('map/', 'mp-title'),
    p('news/', 'nw-title'),
    p('contact/', 'ct-title'),
    p('faq/', 'faq-title'),
    p('data-sources/', 'ds-title'),
    p('privacy/', 'pv-title'),
    p('terms/', 'tm-title'),
    p('accessibility/', 'ac-title'),
    p('sitemap/', 'footer-sitemap'),
  ];
}
