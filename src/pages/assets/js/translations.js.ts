/** assets/js/translations.js: every string in the three languages, for assets/js/i18n.js */
import type { APIRoute } from 'astro';
import { translationsJs } from '../../../lib/i18n';

export const GET: APIRoute = () =>
  new Response(translationsJs(), { headers: { 'Content-Type': 'text/javascript; charset=utf-8' } });
