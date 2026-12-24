/** data/search.json, which the search box on the home page reads */
import type { APIRoute } from 'astro';
import { searchJson } from '../../lib/search';

export const GET: APIRoute = () =>
  new Response(searchJson(), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
