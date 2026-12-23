import { useColorScheme } from 'react-native';

export type Palette = {
  background: string;
  card: string;
  text: string;
  muted: string;
  border: string;
  accent: string;
  onAccent: string;
  correct: string;
  wrong: string;
};

const light: Palette = {
  background: '#F6F7F9',
  card: '#FFFFFF',
  text: '#15181D',
  muted: '#5F6670',
  border: '#DDE1E6',
  accent: '#1F6FEB',
  onAccent: '#FFFFFF',
  correct: '#1A7F37',
  wrong: '#C93C37',
};

const dark: Palette = {
  background: '#0F1216',
  card: '#1A1F26',
  text: '#F2F4F7',
  muted: '#9AA3AE',
  border: '#2B323B',
  accent: '#5B9CFF',
  onAccent: '#0F1216',
  correct: '#3FB950',
  wrong: '#F0666A',
};

export function usePalette(): Palette {
  return useColorScheme() === 'dark' ? dark : light;
}

export const spacing = { xs: 4, s: 8, m: 16, l: 24, xl: 32 } as const;
