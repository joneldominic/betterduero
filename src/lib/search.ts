/** data/search.json: what the search box on the home page looks through (assets/js/search.js) */
import { D, EN, LANGS, STR } from './data';
import { slug } from './format';

/** id, title key, description key, category key, address, extra words people may type */
const SEARCH: [string, string, string, string, string, string][] = [
  ['911', 'hl-911', 'hl-911-d', 'nav-safety', 'services/public-safety/', '911 emergency emerhensiya tabang saklolo'],
  ['police', 'hl-pnp', 'safe-desc', 'nav-safety', 'services/public-safety/', 'pnp police pulis krimen crime'],
  ['mdrrmo', 'hl-mdrrmo', 'safe-desc', 'nav-safety', 'services/public-safety/', 'mdrrmo rescue disaster baha bagyo linog flood typhoon earthquake'],
  ['fire', 'hl-bfp', 'conf-one', 'nav-safety', 'services/public-safety/', 'bfp fire sunog bumbero bombero'],
  ['rhu', 'hl-rhu', 'conf-one', 'nav-safety', 'services/public-safety/', 'rhu health clinic doctor doktor kalusugan panglawas'],
  ['fz-new', 'fz-new', 'fz-new-d', 'nav-business', 'services/business/', "business permit mayor's permit bplo negosyo"],
  ['fz-renew', 'fz-renew', 'fz-renew-d', 'nav-business', 'services/business/', 'business permit renewal bplo negosyo'],
  ['fz-bill', 'fz-bill', 'fz-bill-d', 'nav-tax', 'services/tax-payments/', 'business tax buwis buhis bayad'],
  ['fz-rpt', 'fz-rpt', 'fz-rpt-d', 'nav-tax', 'services/tax-payments/', 'real property tax rpt amilyar land yuta lupa'],
  ['fz-po', 'fz-po', 'fz-po-d', 'nav-tax', 'services/tax-payments/', 'payment order bayad'],
  ['officials', 'gov-h1', 'gov-desc', 'nav-government', 'government/', 'mayor alkalde vice mayor councilor konsehal bajao sangguniang bayan'],
  ['barangays', 'brgy-h1', 'brgy-desc', 'nav-government', 'government/barangays/', 'barangay map mapa kapitan captain'],
  ['ordinances', 'leg-h1', 'leg-desc', 'nav-government', 'legislative/', 'ordinance ordinansa resolution executive order'],
  ['statistics', 'st-h1', 'st-desc', 'nav-statistics', 'statistics/', 'population census voters election eleksyon halalan'],
  ['budget', 'bud-h1', 'bud-desc', 'nav-budget', 'budget/', 'budget badyet gaa dpwh project proyekto road kalsada dalan flood control'],
  ['contracts', 'con-h', 'con-desc', 'nav-budget', 'budget/contracts/', 'dpwh contract kontrata project proyekto road kalsada dalan bridge tulay taytayan flood control building'],
  ['ranking', 'cmci-h', 'cmci-d', 'nav-statistics', 'statistics/', 'competitiveness cmci dti ranking ranggo index'],
  ['places', 'pl-h1', 'pl-desc', 'nav-places', 'places/', 'tourism church simbahan eskaya camp verde fiesta pista sagungan buko-buko anay hiking mountain bundok bukid'],
  ['contact', 'ct-h1', 'ct-desc', 'nav-contact', 'contact/', 'contact munisipyo municipal hall'],
];

/** A string in every language, English where a translation is missing */
function tri(key: string): Record<string, string> {
  return Object.fromEntries(LANGS.map((lang) => [lang, STR[lang][key] ?? EN[key]]));
}

export function searchJson(): string {
  const entries: object[] = SEARCH.map(([id, a, b, c, url, words]) => ({
    id,
    title: tri(a),
    description: tri(b),
    category: tri(c),
    categoryId: c,
    url,
    keywords: words.split(/\s+/),
  }));
  const o = D.officials;
  const council = o.sangguniang_bayan_elected_2025.members.filter((x) => x.name !== o.vice_mayor.name);
  const people: [{ name: string }, string][] = [
    [o.mayor, 'role-mayor'],
    [o.vice_mayor, 'role-vice'],
    ...council.map((x): [{ name: string }, string] => [x, 'gov-sb']),
  ];
  for (const [x, role] of people) {
    entries.push({
      id: slug(x.name),
      title: { en: x.name },
      description: tri(role),
      category: tri('nav-officials'),
      categoryId: 'nav-government',
      url: `government/officials/${slug(x.name)}/`,
      keywords: x.name.toLowerCase().split(/\s+/),
    });
  }
  for (const b of D.barangays) {
    entries.push({
      id: b.slug,
      title: { en: 'Barangay ' + b.name },
      description: {},
      category: tri('nav-barangays'),
      categoryId: 'nav-barangays',
      url: `government/barangays/${b.slug}/`,
      keywords: [b.name.toLowerCase(), ...b.officials.captain.name.toLowerCase().split(/\s+/)],
    });
  }
  const popular = ['business permit', 'amilyar', 'police', 'barangay'];
  return JSON.stringify({ popular, entries }, null, 1) + '\n';
}
