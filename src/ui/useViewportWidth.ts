import { useSyncExternalStore } from 'react';
import { Platform } from 'react-native';

const isWeb = Platform.OS === 'web' && typeof window !== 'undefined';

function subscribe(onChange: () => void): () => void {
  if (!isWeb) return () => {};
  window.addEventListener('resize', onChange);
  return () => window.removeEventListener('resize', onChange);
}

const getSnapshot = () => (isWeb ? window.innerWidth : 0);
const getServerSnapshot = () => 0;

/**
 * The window width on the web, 0 on native and during static rendering. The
 * pre-rendered HTML is built with 0, and the value only switches to the real
 * width after hydration, so the markup React hydrates matches what the server
 * produced (a style that differs between the two is not corrected).
 */
export function useViewportWidth(): number {
  return useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
}
