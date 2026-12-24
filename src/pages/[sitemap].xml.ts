/**
 * sitemap.xml, for search engines. It needs the site's full address, so it is only made once
 * public/data/site.json has a url; until then this route has no pages.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { SITE } from '../lib/data';
import { allPages } from '../lib/pages';

export const getStaticPaths: GetStaticPaths = () => (SITE.url ? [{ params: { sitemap: 'sitemap' } }] : []);

export const GET: APIRoute = () => {
  const root = SITE.url.replace(/\/+$/, '');
  const urls = allPages()
    .map((p) => `  <url><loc>${root}/${p.path}</loc><lastmod>${SITE.updated}</lastmod></url>\n`)
    .join('');
  return new Response(
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
      `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } }
  );
};
