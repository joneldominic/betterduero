/** manifest.webmanifest: lets a phone add the site to its home screen */
import type { APIRoute } from 'astro';
import { en } from '../lib/i18n';

export const GET: APIRoute = () => {
  const manifest = {
    name: 'Better Duero, a community portal',
    short_name: 'Better Duero',
    description: en('hero-sub'),
    start_url: './',
    scope: './',
    display: 'standalone',
    background_color: '#ffffff',
    theme_color: '#0032a0',
    lang: 'en',
    categories: ['government', 'utilities'],
    icons: [{ src: 'assets/images/logo/favicon.svg', sizes: 'any', type: 'image/svg+xml' }],
    shortcuts: [
      { name: en('safe-h1'), url: 'services/public-safety/' },
      { name: en('svc-title'), url: 'services/' },
      { name: en('bud-title'), url: 'budget/' },
    ],
  };
  return new Response(JSON.stringify(manifest, null, 2) + '\n', {
    headers: { 'Content-Type': 'application/manifest+json; charset=utf-8' },
  });
};
