#!/usr/bin/env node
/**
 * Writes dist/sitemap.xml from the pages that `expo export` produced, so search
 * engines find the area and question pages, and copies index.html to 404.html
 * so that GitHub Pages serves the app for paths it has no file for (exam
 * results, for instance), letting the router take over.
 *
 *   node scripts/sitemap.mjs            (after `npx expo export --platform web`)
 */
import { copyFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const SITE = 'https://t0as1.github.io/fe-electrical-prep';
const dist = join(process.cwd(), 'dist');
const skip = new Set(['404.html', '+not-found.html', '_sitemap.html', 'exam/run.html', 'exam/result/[id].html', 'area/[id].html', 'question/[id].html']);

const pages = [];
(function walk(dir) {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) {
      // Route groups such as (tabs) are exported as duplicate pages under their bracketed name; the real pages sit at the root.
      if (name !== '_expo' && name !== 'assets' && !name.startsWith('(')) walk(full);
    } else if (name.endsWith('.html')) {
      const rel = relative(dist, full).split('\\').join('/');
      // Quiz pages are reached from their course, not from search.
      if (!skip.has(rel) && !rel.startsWith('quiz/')) pages.push(rel);
    }
  }
})(dist);

const urls = pages
  .sort()
  .map((rel) => {
    const path = rel === 'index.html' ? '' : rel.replace(/\/index\.html$/, '').replace(/\.html$/, '');
    const priority = rel === 'index.html' ? '1.0' : rel.startsWith('question/') ? '0.5' : '0.8';
    return `  <url><loc>${SITE}/${path}</loc><priority>${priority}</priority></url>`;
  })
  .join('\n');

writeFileSync(join(dist, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`);
copyFileSync(join(dist, 'index.html'), join(dist, '404.html'));
console.log(`sitemap: ${pages.length} pages; 404.html written`);
