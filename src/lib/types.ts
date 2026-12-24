/** The shapes of the JSON files in public/data/ and i18n/. Only the fields the pages read. */

export interface Source {
  label: string;
  url: string;
  /** The day someone checked the source, as 2026-12-23 */
  checked?: string;
}

export interface Sourced<T> {
  value: T;
  sources: Source[];
}

export interface Photo {
  file: string;
  credit: string;
  license: string;
  license_url: string;
  url: string;
  width?: number;
  height?: number;
}

export interface Person {
  name?: string;
  photo?: Photo;
}

export interface Official extends Person {
  name: string;
  sources: Source[];
}

export interface Candidate {
  name: string;
  party: string;
  votes: number;
}

export interface Hotline {
  label: string;
  numbers: string[];
  confidence: 'national' | 'two_sources' | 'one_source';
  email?: string;
  sources?: Source[];
}

export interface Barangay {
  name: string;
  slug: string;
  psgc: string;
  population_2024: number;
  population_2020: number;
  type: string;
  poblacion: boolean;
  officials: { captain: Person & { name: string }; council: string[]; sk: string };
}

export interface Place {
  name: string;
  barangay: string | null;
  barangay_source?: Source;
  sources: Source[];
  photo?: Photo & { width: number; height: number };
}

export interface SiteContent {
  profile: {
    tagline: Sourced<string>;
    population_2024: Sourced<number>;
    population_2020: Sourced<number>;
    population_2015: Sourced<number>;
    income_class: Sourced<string>;
    barangay_count: Sourced<number>;
    municipal_hall_photo: Photo & { width: number; height: number };
    municipal_hall_coordinates: { lat: number; lng: number; sources: Source[] };
    land_area_km2: { candidates: { value: number; source: Source }[] };
    vision_mission: { vision: string; mission: string; sources: Source[] };
    [key: string]: unknown;
  };
  officials: {
    mayor: Official;
    vice_mayor: Official;
    conflict: { official_source: Source };
    sangguniang_bayan_elected_2025: { members: Candidate[]; sources: Source[] };
    salary: {
      income_class: string;
      percent_of_national: number;
      step: number;
      grades: Record<string, number>;
      national: Record<string, Record<string, number>>;
      fourth_class: Record<string, Record<string, number>>;
      sources: Source[];
    };
  };
  election_2025: {
    registered_voters: number;
    mayor: Candidate[];
    vice_mayor: Candidate[];
    sources: Source[];
  };
  hotlines: Hotline[];
  online_services: { name: string; url: string }[];
  online_services_sources: Source[];
  offices: { required: string[]; sources: Source[] };
  full_disclosure: { url: string };
  barangays: Barangay[];
  barangays_sources: Source[];
  barangay_officials: { source: Source; term_source: Source };
  history: { year: string; text: string; sources: Source[] }[];
  fiesta: { sources: Source[]; also: { source: Source } };
  tourist_spots: Place[];
  national_budget: { flagged: number };
  competitiveness: {
    years: { year: number; rank: number; towns: number; score: number | null }[];
    pillars_year: number;
    pillars: { key: string; rank: number; score: number }[];
    sources: Source[];
  };
  budget_2027: { school: string; lines: { key: string; amount_php: number }[]; sources: Source[] };
  [key: string]: unknown;
}

export interface BudgetFlag {
  code: string;
  reason: string;
}

export interface BudgetLine {
  id: number;
  title: string;
  department: string;
  amounts_php: Record<string, number | null>;
  records_merged: number;
  flags: BudgetFlag[];
  related_ids?: number[];
}

export interface Budget {
  about: {
    source: string;
    retrieved_at: string;
    disclaimer: { title: string; text: string; url: string };
  };
  summary: { total_php_without_other_town_or_shared: Record<string, number> };
  lines: BudgetLine[];
}

export interface Contract {
  url: string;
  description: string;
  status: string;
  progress: number;
  amount_php: number | null;
  year: number;
}

export interface Contracts {
  about: { retrieved: string; list_downloaded: string };
  contracts: Contract[];
}

export interface NewsItem {
  date: string;
  kind: string;
  key: string;
  link: string;
  sources?: Source[];
}

export interface OsmPlace {
  osm: string;
  name: string;
  kind: string;
  category: string;
  lat: number;
  lng: number;
  barangay: string | null;
}

export interface Site {
  name: string;
  url: string;
  base_path: string;
  repo: string;
  official_site: string;
  version: string;
  updated: string;
}

export type Strings = Record<string, string>;
