// @ts-check
import { defineConfig } from 'astro/config';
import betterDuero from './src/integrations/better-duero.ts';

// Static pages only. Each page is src/pages/<path>/index.astro, so 'preserve' keeps the addresses
// of the Python build (government/barangays/san-pedro/) and still writes 404.html and offline.html.
export default defineConfig({
  output: 'static',
  outDir: 'dist',
  trailingSlash: 'always',
  build: { format: 'preserve' },
  // Keep the HTML as written, so the pages stay readable and comparable
  compressHTML: false,
  integrations: [betterDuero()],
});
