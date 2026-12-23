import { useEffect, useSyncExternalStore } from 'react';

import { AREAS, type AreaId } from '@/data/areas';
import { QUESTIONS, questionById } from '@/data/bank';
import { createStore } from './storage';

/** The last answer given to a question in practice. */
export type Answer = { picked: 0 | 1 | 2 | 3; correct: boolean; at: string };

export type ExamAreaScore = { area: AreaId; asked: number; correct: number };

export type ExamResult = {
  id: string;
  startedAt: string;
  finishedAt: string;
  /** Seconds the exam allowed and seconds actually used. */
  allowedSeconds: number;
  usedSeconds: number;
  questionIds: string[];
  /** Index of the picked option per question, or null when left blank. */
  picks: (0 | 1 | 2 | 3 | null)[];
  correct: number;
  byArea: ExamAreaScore[];
};

export type Progress = {
  answers: Record<string, Answer>;
  exams: ExamResult[];
};

const EMPTY: Progress = { answers: {}, exams: [] };

const store = createStore<Progress>('feprep.progress.v1', EMPTY, (raw) => {
  const r = (raw ?? {}) as Partial<Progress>;
  return {
    answers: r.answers && typeof r.answers === 'object' ? r.answers : {},
    exams: Array.isArray(r.exams) ? r.exams : [],
  };
});

export function useProgress(): Progress {
  useEffect(() => {
    void store.load();
  }, []);
  return useSyncExternalStore(store.subscribe, store.get, store.get);
}

export function useProgressLoaded(): boolean {
  return useSyncExternalStore(store.subscribe, store.isLoaded, store.isLoaded);
}

export function recordAnswer(questionId: string, picked: 0 | 1 | 2 | 3): void {
  const q = questionById(questionId);
  if (!q) return;
  store.set((p) => ({
    ...p,
    answers: {
      ...p.answers,
      [questionId]: { picked, correct: picked === q.answer, at: new Date().toISOString() },
    },
  }));
}

export function saveExam(result: ExamResult): void {
  store.set((p) => ({ ...p, exams: [result, ...p.exams].slice(0, 50) }));
}

export function resetProgress(): void {
  store.reset();
}

export type AreaProgress = { area: AreaId; total: number; answered: number; correct: number };

export function progressByArea(p: Progress): AreaProgress[] {
  const rows = new Map<AreaId, AreaProgress>(
    AREAS.map((a) => [a.id, { area: a.id, total: 0, answered: 0, correct: 0 }]),
  );
  for (const q of QUESTIONS) {
    const row = rows.get(q.area)!;
    row.total += 1;
    const a = p.answers[q.id];
    if (a) {
      row.answered += 1;
      if (a.correct) row.correct += 1;
    }
  }
  return [...rows.values()];
}

export function overallProgress(p: Progress): { answered: number; correct: number; total: number } {
  let answered = 0;
  let correct = 0;
  for (const q of QUESTIONS) {
    const a = p.answers[q.id];
    if (a) {
      answered += 1;
      if (a.correct) correct += 1;
    }
  }
  return { answered, correct, total: QUESTIONS.length };
}
