import { useEffect, useSyncExternalStore } from 'react';

import { createStore } from './storage';

/**
 * A practice session that walks through a fixed list of questions: today's
 * mix or the spaced-review queue. The question screen, opened with
 * `mode=queue`, takes "next" from here instead of from the area order. Saved
 * so a page refresh resumes the session.
 */
export type QueueKind = 'daily' | 'review';

export type Queue = {
  kind: QueueKind;
  title: string;
  ids: string[];
  startedAt: string;
};

const store = createStore<Queue | null>('feprep.queue.v1', null, (raw) => {
  const r = raw as Partial<Queue> | null;
  if (!r || (r.kind !== 'daily' && r.kind !== 'review') || !Array.isArray(r.ids) || r.ids.length === 0) return null;
  return {
    kind: r.kind,
    title: typeof r.title === 'string' ? r.title : r.kind === 'daily' ? 'Daily 10' : 'Review',
    ids: r.ids.filter((id): id is string => typeof id === 'string'),
    startedAt: typeof r.startedAt === 'string' ? r.startedAt : new Date().toISOString(),
  };
});

export function useQueue(): Queue | null {
  useEffect(() => {
    void store.load();
  }, []);
  return useSyncExternalStore(store.subscribe, store.get, store.get);
}

export function startQueue(kind: QueueKind, title: string, ids: string[]): void {
  store.set({ kind, title, ids, startedAt: new Date().toISOString() });
}

export function clearQueue(): void {
  store.reset();
}

/** Position of a question in the current session, or null when it is not part of one. */
export function queuePosition(queue: Queue | null, questionId: string): { index: number; total: number } | null {
  if (!queue) return null;
  const index = queue.ids.indexOf(questionId);
  return index === -1 ? null : { index, total: queue.ids.length };
}
