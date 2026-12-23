import { ScrollViewStyleReset, useServerDocumentContext } from 'expo-router/html';
import type { PropsWithChildren } from 'react';

/** Where the site is served from; matches `experiments.baseUrl` in app.json. */
const BASE = process.env.EXPO_BASE_URL ?? '/fe-electrical-prep';
const SITE = `https://t0as1.github.io${BASE}`;

/**
 * The HTML shell of every statically exported web page. This only runs in
 * Node.js at export time; the native apps ignore it. `headNodes` carries the
 * metadata and `bodyNodes` the JavaScript bundles, so both must be rendered.
 */
export default function Root({ children }: PropsWithChildren) {
  const { headNodes, bodyNodes, htmlAttributes, bodyAttributes } = useServerDocumentContext();
  return (
    <html lang="en" {...htmlAttributes}>
      <head>
        <meta charSet="utf-8" />
        <meta httpEquiv="X-UA-Compatible" content="IE=edge" />
        <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no, viewport-fit=cover" />
        <meta name="theme-color" content="#1F6FEB" />
        <meta name="color-scheme" content="light dark" />
        <link rel="icon" href={`${BASE}/favicon.png`} type="image/png" />
        <link rel="apple-touch-icon" href={`${BASE}/apple-touch-icon.png`} />
        <link rel="manifest" href={`${BASE}/manifest.json`} />
        <meta name="apple-mobile-web-app-title" content="FE Prep" />
        <meta property="og:type" content="website" />
        <meta property="og:site_name" content="FE Electrical Exam Prep" />
        <meta property="og:image" content={`${SITE}/og.png`} />
        <meta property="og:image:width" content="1200" />
        <meta property="og:image:height" content="630" />
        <meta name="twitter:card" content="summary_large_image" />
        <link
          rel="preload"
          href={`${BASE}/fonts/SpaceGrotesk-Bold.woff2`}
          as="font"
          type="font/woff2"
          crossOrigin="anonymous"
        />
        <ScrollViewStyleReset />
        <style dangerouslySetInnerHTML={{ __html: baseStyles(BASE) }} />
        {headNodes}
      </head>
      <body {...bodyAttributes}>
        {children}
        {bodyNodes}
      </body>
    </html>
  );
}

const baseStyles = (base: string) => `
@font-face {
  font-family: 'Space Grotesk';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('${base}/fonts/SpaceGrotesk-Medium.woff2') format('woff2');
}
@font-face {
  font-family: 'Space Grotesk';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('${base}/fonts/SpaceGrotesk-Bold.woff2') format('woff2');
}
html, body { background: #F3F5F8; }
@media (prefers-color-scheme: dark) { html, body { background: #0F1216; } }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
`;
