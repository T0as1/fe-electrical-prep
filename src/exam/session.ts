import { useEffect, useSyncExternalStore } from 'react';

import { AREAS, type AreaId } from '@/data/areas';
import { questionById } from '@/data/bank';
import type { Question } from '@/data/types';
import { saveExam, type ExamAreaScore, type ExamResult } from '@/store/progress';
import { createStore } from '@/store/storage';
import { allowedSeconds, generateExam } from './generate';

/**
 * The exam in progress, kept on the device so that closing the app (or
 * refreshing the page) in the middle of an exam does not lose it. The clock
 * keeps running while the app is closed, as it would in the exam room.
 */
export type ExamSession = {
  id: string;
  startedAt: string;
  allowedSeconds: number;
  questionIds: string[];
  picks: (0 | 1 | 2 | 3 | null)[];
  flagged: boolean[];
  current: number;
};

const store = createStore<ExamSession | null>('feprep.exam.v1', null, (raw) => {
  const s = raw as Partial<ExamSession> | null;
  if (!s || !Array.isArray(s.questionIds) || !s.startedAt) return null;
  const n = s.questionIds.length;
  return {
    id: typeof s.id === 'string' ? s.id : String(Date.now()),
    startedAt: s.startedAt,
    allowedSeconds: typeof s.allowedSeconds === 'number' ? s.allowedSeconds : allowedSeconds(n),
    questionIds: s.questionIds,
    picks: Array.isArray(s.picks) && s.picks.length === n ? s.picks : new Array(n).fill(null),
    flagged: Array.isArray(s.flagged) && s.flagged.length === n ? s.flagged : new Array(n).fill(false),
    current: typeof s.current === 'number' ? Math.min(Math.max(0, s.current), n - 1) : 0,
  };
});

export function useExamSession(): { session: ExamSession | null; loaded: boolean } {
  useEffect(() => {
    void store.load();
  }, []);
  const session = useSyncExternalStore(store.subscribe, store.get, store.get);
  const loaded = useSyncExternalStore(store.subscribe, store.isLoaded, store.isLoaded);
  return { session, loaded };
}

export function startExam(size: number, pool: readonly Question[]): ExamSession {
  const questions = generateExam(size, pool);
  const session: ExamSession = {
    id: `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`,
    startedAt: new Date().toISOString(),
    allowedSeconds: allowedSeconds(questions.length),
    questionIds: questions.map((q) => q.id),
    picks: new Array(questions.length).fill(null),
    flagged: new Array(questions.length).fill(false),
    current: 0,
  };
  store.set(session);
  return session;
}

export function pick(index: number, option: 0 | 1 | 2 | 3 | null): void {
  store.set((s) => {
    if (!s) return s;
    const picks = [...s.picks];
    picks[index] = option;
    return { ...s, picks };
  });
}

export function toggleFlag(index: number): void {
  store.set((s) => {
    if (!s) return s;
    const flagged = [...s.flagged];
    flagged[index] = !flagged[index];
    return { ...s, flagged };
  });
}

export function goTo(index: number): void {
  store.set((s) => (s ? { ...s, current: Math.min(Math.max(0, index), s.questionIds.length - 1) } : s));
}

export function abandonExam(): void {
  store.reset();
}

export function secondsLeft(session: ExamSession, now = Date.now()): number {
  const elapsed = (now - Date.parse(session.startedAt)) / 1000;
  return Math.max(0, Math.round(session.allowedSeconds - elapsed));
}

/** Score the session, save it to the exam history and clear it. */
export function finishExam(session: ExamSession): ExamResult {
  const byArea = new Map<AreaId, ExamAreaScore>(AREAS.map((a) => [a.id, { area: a.id, asked: 0, correct: 0 }]));
  let correct = 0;
  session.questionIds.forEach((id, i) => {
    const q = questionById(id);
    if (!q) return;
    const row = byArea.get(q.area)!;
    row.asked += 1;
    if (session.picks[i] === q.answer) {
      row.correct += 1;
      correct += 1;
    }
  });
  const finishedAt = new Date();
  const result: ExamResult = {
    id: session.id,
    startedAt: session.startedAt,
    finishedAt: finishedAt.toISOString(),
    allowedSeconds: session.allowedSeconds,
    usedSeconds: Math.min(
      session.allowedSeconds,
      Math.round((finishedAt.getTime() - Date.parse(session.startedAt)) / 1000),
    ),
    questionIds: session.questionIds,
    picks: session.picks,
    correct,
    byArea: [...byArea.values()].filter((r) => r.asked > 0),
  };
  saveExam(result);
  store.reset();
  return result;
}
