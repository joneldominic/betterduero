/** robots.txt: every page may be indexed. Names sitemap.xml once public/data/site.json has a url. */
import type { APIRoute } from 'astro';
import { SITE } from '../lib/data';

export const GET: APIRoute = () => {
  const map = SITE.url ? `\nSitemap: ${SITE.url.replace(/\/+$/, '')}/sitemap.xml\n` : '';
  return new Response(`User-agent: *\nAllow: /\n${map}`, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
