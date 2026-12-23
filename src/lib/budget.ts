/** National budget lines and DPWH contracts: groups, addresses and order. */
import { BUDGET, CONTRACTS, D, EN, assert } from './data';
import { day, slug } from './format';
import type { BudgetLine, Contract, Source } from './types';

export type Group = 'counted' | 'shared' | 'pilar';

export function groupOf(line: BudgetLine): Group {
  const codes = new Set(line.flags.map((f) => f.code));
  if (codes.has('likely_other_town')) return 'pilar';
  return codes.has('shared_with_other_town') ? 'shared' : 'counted';
}

/** The tag of each group: string key and extra class */
export const GROUP_TAG: Record<Group, [string, string]> = {
  counted: ['bud-counted', ''],
  shared: ['bud-shared', ' tag-group--out'],
  pilar: ['bud-pilar', ' tag-group--out'],
};

/** The years with an amount, newest first */
export function amounts(line: BudgetLine): [string, number][] {
  return Object.entries(line.amounts_php)
    .filter((e): e is [string, number] => Boolean(e[1]))
    .sort((a, b) => (a[0] < b[0] ? 1 : a[0] > b[0] ? -1 : 0));
}

/**
 * The address of a line's page: its title and first year, which stay the same when the data
 * is refreshed. The id in the data does not.
 */
export function budgetSlug(line: BudgetLine): string {
  const words = slug(line.title).slice(0, 70).replace(/^-+|-+$/g, '');
  const first = Math.min(...amounts(line).map(([y]) => Number(y)));
  return `${words}-${first}`;
}

/** Newest budget year first, then the largest amount, then the title */
export function budgetOrder(a: BudgetLine, b: BudgetLine): number {
  const key = (l: BudgetLine): [number, number, string] => {
    const got = amounts(l);
    return [-Math.max(...got.map(([y]) => Number(y))), -Math.max(...got.map(([, n]) => n)), l.title];
  };
  const [x, y] = [key(a), key(b)];
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  return 0;
}

export function sortedLines(lines: BudgetLine[]): BudgetLine[] {
  return [...lines].sort(budgetOrder);
}

function escapeRegExp(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

/** True when text names this place as a whole word */
export function names(text: string, name: string, ignoreCase = false): boolean {
  return new RegExp(`\\b${escapeRegExp(name)}\\b`, ignoreCase ? 'i' : '').test(text);
}

/** The budget lines whose title names this barangay as a whole word */
export function barangayLines(name: string): BudgetLine[] {
  return BUDGET.lines.filter((l) => names(l.title, name));
}

/** The string keys of a line's flags. Stops the build if a reason no longer matches its string. */
export function flagKeys(line: BudgetLine): string[] {
  return line.flags.map((f) => {
    const k = `flag-${f.code}` + (f.code === 'several_records_merged' ? `-${line.records_merged}` : '');
    assert(EN[k] === f.reason, k);
    return k;
  });
}

/** The totals of each group by year, checked against the totals in the budget file */
export const YEARS = Array.from({ length: 7 }, (_, i) => String(2020 + i));
export const TOTALS: Record<Group, Record<string, number>> = (() => {
  const totals = Object.fromEntries(
    (['counted', 'shared', 'pilar'] as Group[]).map((g) => [g, Object.fromEntries(YEARS.map((y) => [y, 0]))])
  ) as Record<Group, Record<string, number>>;
  for (const l of BUDGET.lines) {
    for (const [y, n] of Object.entries(l.amounts_php)) totals[groupOf(l)][y] += n ?? 0;
  }
  // The totals in the budget file were worked out separately. Stop if they differ.
  const want = BUDGET.summary.total_php_without_other_town_or_shared;
  assert(
    Object.keys(want).length === YEARS.length && YEARS.every((y) => totals.counted[y] === want[y]),
    'the budget totals no longer match the budget file'
  );
  assert(
    BUDGET.lines.filter((l) => l.flags.length > 0).length === D.national_budget.flagged,
    'the number of flagged budget lines changed'
  );
  const slugs = BUDGET.lines.map(budgetSlug);
  assert(new Set(slugs).size === slugs.length, 'two budget lines would share an address');
  return totals;
})();

export const CONTRACT_STATUS: Record<string, string> = {
  Completed: 'con-done',
  'On-Going': 'con-going',
  'For Procurement': 'con-bidding',
  'Not Yet Started': 'con-waiting',
  Terminated: 'con-ended',
};

export const CONTRACT_SOURCE: Source[] = [
  {
    label:
      'DPWH contract list, downloaded by BetterGov.ph on ' +
      day({ label: 'DPWH', checked: CONTRACTS.about.list_downloaded }),
    url: 'https://budget.bettergov.ph/docs',
    checked: CONTRACTS.about.retrieved,
  },
];

/** The contracts whose description names this barangay */
export function barangayContracts(name: string): Contract[] {
  return CONTRACTS.contracts.filter((c) => names(c.description, name, true));
}
