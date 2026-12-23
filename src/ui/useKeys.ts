import { useEffect } from 'react';
import { Platform } from 'react-native';

/**
 * Keyboard shortcuts on the web: a map from key (as in KeyboardEvent.key,
 * lower-cased) to handler. Ignored while typing in a field, with modifier
 * keys held, and on the native apps.
 */
export function useKeys(handlers: Record<string, (() => void) | undefined>) {
  useEffect(() => {
    if (Platform.OS !== 'web' || typeof document === 'undefined') return undefined;
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey || e.defaultPrevented) return;
      const target = e.target as HTMLElement | null;
      const tag = target?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target?.isContentEditable) return;
      const handler = handlers[e.key.toLowerCase()];
      if (handler) {
        e.preventDefault();
        handler();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [handlers]);
}
