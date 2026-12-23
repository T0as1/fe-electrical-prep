import AsyncStorage from '@react-native-async-storage/async-storage';

/**
 * Tiny persisted store: a JSON value under one key, loaded once, written on
 * every change, read through useSyncExternalStore. On the phone the value
 * lives in the app's private storage; on the web it lives in the browser's
 * localStorage for this site. Nothing leaves the device.
 */
export function createStore<T>(key: string, initial: T, migrate?: (raw: unknown) => T) {
  let value = initial;
  let loaded = false;
  let loading: Promise<void> | null = null;
  const listeners = new Set<() => void>();

  const notify = () => listeners.forEach((l) => l());

  const load = () => {
    if (!loading) {
      loading = AsyncStorage.getItem(key)
        .then((raw) => {
          if (raw != null) {
            const parsed: unknown = JSON.parse(raw);
            value = migrate ? migrate(parsed) : (parsed as T);
          }
        })
        .catch(() => {
          // Unreadable storage: start from the initial value rather than crash.
        })
        .finally(() => {
          loaded = true;
          notify();
        });
    }
    return loading;
  };

  const set = (next: T | ((current: T) => T)) => {
    value = typeof next === 'function' ? (next as (current: T) => T)(value) : next;
    notify();
    AsyncStorage.setItem(key, JSON.stringify(value)).catch(() => {
      // Storage full or unavailable: the in-memory value still works for this session.
    });
  };

  const reset = () => {
    value = initial;
    notify();
    AsyncStorage.removeItem(key).catch(() => {});
  };

  return {
    get: () => value,
    isLoaded: () => loaded,
    load,
    set,
    reset,
    subscribe: (listener: () => void) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

export type Store<T> = ReturnType<typeof createStore<T>>;
