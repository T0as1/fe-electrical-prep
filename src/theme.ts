import { useSyncExternalStore } from 'react';
import { Appearance, Platform, useWindowDimensions } from 'react-native';

export type Palette = {
  background: string;
  card: string;
  cardAlt: string;
  text: string;
  muted: string;
  border: string;
  accent: string;
  accentSoft: string;
  onAccent: string;
  correct: string;
  wrong: string;
  warn: string;
};

const light: Palette = {
  background: '#F3F5F8',
  card: '#FFFFFF',
  cardAlt: '#E9EEF5',
  text: '#15181D',
  muted: '#5F6670',
  border: '#D9DEE5',
  accent: '#1F6FEB',
  accentSoft: '#E3EDFD',
  onAccent: '#FFFFFF',
  correct: '#1A7F37',
  wrong: '#C93C37',
  warn: '#9A6700',
};

const dark: Palette = {
  background: '#0F1216',
  card: '#1A1F26',
  cardAlt: '#232A33',
  text: '#F2F4F7',
  muted: '#9AA3AE',
  border: '#2B323B',
  accent: '#5B9CFF',
  accentSoft: '#1C2A42',
  onAccent: '#0F1216',
  correct: '#3FB950',
  wrong: '#F0666A',
  warn: '#E3B341',
};

function subscribeScheme(onChange: () => void) {
  const sub = Appearance.addChangeListener(onChange);
  return () => sub.remove();
}

function getScheme(): 'light' | 'dark' {
  return Appearance.getColorScheme() === 'dark' ? 'dark' : 'light';
}

/**
 * The colour scheme as an external store. The static web pages are rendered
 * light; this hook reports 'light' on the server and re-renders with the real
 * scheme once the page is live, which plain useColorScheme does not do after
 * hydration.
 */
export function useColorSchemeName(): 'light' | 'dark' {
  return useSyncExternalStore(subscribeScheme, getScheme, () => 'light');
}

export function usePalette(): Palette {
  return useColorSchemeName() === 'dark' ? dark : light;
}

export const spacing = { xs: 4, s: 8, m: 16, l: 24, xl: 32 } as const;

/** Content column: full width on phones, a readable column on wide screens. */
export const MAX_CONTENT_WIDTH = 760;

export function useWide(): boolean {
  const { width } = useWindowDimensions();
  return width >= 700;
}

/** A light wash of a colour for backgrounds, 20% opacity. */
export function tint(hex: string): string {
  return `${hex}33`;
}

export const monospace = Platform.select({
  ios: 'Menlo',
  android: 'monospace',
  default: 'ui-monospace, Menlo, monospace',
});

/**
 * The display face for titles, headings and big numbers: Space Grotesk,
 * self-hosted on the web (see +html.tsx). The native apps use the system
 * font until the font is bundled with the expo-font plugin for the stores.
 */
export const displayFont = Platform.select({
  web: "'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
  default: undefined,
});

/** Style for display text at a given weight; the family is only set where the font exists. */
export function display(weight: '500' | '700' = '700'): { fontFamily?: string; fontWeight: '500' | '700' } {
  return displayFont ? { fontFamily: displayFont, fontWeight: weight } : { fontWeight: weight };
}
