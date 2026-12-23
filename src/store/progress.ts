import { useEffect, useSyncExternalStore } from 'react';

import { AREAS, type AreaId } from '@/data/areas';
import { QUESTIONS, questionById } from '@/data/bank';
import {
  DEFAULT_EQUIPPED,
  XP,
  dayKey,
  levelForXp,
  masteryStars,
  stageForLevel,
  streakFrom,
  unlockedCosmetics,
  type GameStats,
  type Slot,
  type Stage,
} from '@/game/rules';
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
  /** XP earned for this exam. */
  xp?: number;
};

export type Progress = {
  answers: Record<string, Answer>;
  exams: ExamResult[];
  /** Total XP ever earned. */
  xp: number;
  /** Questions answered per local day, YYYY-MM-DD, for streaks. */
  days: Record<string, number>;
  /** The cosmetic equipped in each slot of the robot. */
  equipped: Record<Slot, string>;
  robotName: string;
};

export const DEFAULT_ROBOT_NAME = 'Volt';

const EMPTY: Progress = {
  answers: {},
  exams: [],
  xp: 0,
  days: {},
  equipped: { ...DEFAULT_EQUIPPED },
  robotName: DEFAULT_ROBOT_NAME,
};

const store = createStore<Progress>('feprep.progress.v1', EMPTY, (raw) => {
  const r = (raw ?? {}) as Partial<Progress>;
  const answers = r.answers && typeof r.answers === 'object' ? r.answers : {};
  const exams = Array.isArray(r.exams) ? r.exams : [];
  return {
    answers,
    exams,
    // Progress saved before the game layer existed gets XP for what it already holds.
    xp: typeof r.xp === 'number' ? r.xp : backfillXp(answers, exams),
    days: r.days && typeof r.days === 'object' ? r.days : backfillDays(answers, exams),
    equipped: { ...DEFAULT_EQUIPPED, ...(r.equipped && typeof r.equipped === 'object' ? r.equipped : {}) },
    robotName: typeof r.robotName === 'string' && r.robotName.trim() ? r.robotName : DEFAULT_ROBOT_NAME,
  };
});

function backfillXp(answers: Record<string, Answer>, exams: ExamResult[]): number {
  let xp = 0;
  for (const a of Object.values(answers)) xp += XP.answer + (a.correct ? XP.correct : 0);
  for (const e of exams) xp += examXp(e);
  return xp;
}

function backfillDays(answers: Record<string, Answer>, exams: ExamResult[]): Record<string, number> {
  const days: Record<string, number> = {};
  for (const a of Object.values(answers)) {
    const k = dayKey(new Date(a.at));
    days[k] = (days[k] ?? 0) + 1;
  }
  for (const e of exams) {
    const k = dayKey(new Date(e.finishedAt));
    days[k] = (days[k] ?? 0) + e.picks.filter((p) => p !== null).length;
  }
  return days;
}

export function examXp(e: Pick<ExamResult, 'questionIds' | 'correct'>): number {
  const pct = (e.correct / e.questionIds.length) * 100;
  return XP.examPerQuestion * e.questionIds.length + (pct >= 70 ? XP.examPass : 0);
}

export function useProgress(): Progress {
  useEffect(() => {
    void store.load();
  }, []);
  return useSyncExternalStore(store.subscribe, store.get, store.get);
}

export function useProgressLoaded(): boolean {
  return useSyncExternalStore(store.subscribe, store.isLoaded, store.isLoaded);
}

export type Gain = {
  xp: number;
  levelBefore: number;
  levelAfter: number;
  stageBefore: Stage;
  stageAfter: Stage;
  firstTry: boolean;
};

function bump(p: Progress, gained: number, questionsToday: number): Progress {
  const today = dayKey();
  return { ...p, xp: p.xp + gained, days: { ...p.days, [today]: (p.days[today] ?? 0) + questionsToday } };
}

export function recordAnswer(questionId: string, picked: 0 | 1 | 2 | 3): Gain | null {
  const q = questionById(questionId);
  if (!q) return null;
  const before = store.get();
  const correct = picked === q.answer;
  const firstTry = !before.answers[questionId];
  const gained = XP.answer + (correct ? XP.correct : 0) + (correct && firstTry ? XP.firstTryCorrect : 0);
  store.set((p) =>
    bump(
      { ...p, answers: { ...p.answers, [questionId]: { picked, correct, at: new Date().toISOString() } } },
      gained,
      1,
    ),
  );
  return gainBetween(before.xp, before.xp + gained, firstTry);
}

export function saveExam(result: ExamResult): Gain {
  const before = store.get();
  const gained = examXp(result);
  const answered = result.picks.filter((p) => p !== null).length;
  store.set((p) => bump({ ...p, exams: [{ ...result, xp: gained }, ...p.exams].slice(0, 50) }, gained, answered));
  return gainBetween(before.xp, before.xp + gained, false);
}

function gainBetween(xpBefore: number, xpAfter: number, firstTry: boolean): Gain {
  const levelBefore = levelForXp(xpBefore);
  const levelAfter = levelForXp(xpAfter);
  return {
    xp: xpAfter - xpBefore,
    levelBefore,
    levelAfter,
    stageBefore: stageForLevel(levelBefore),
    stageAfter: stageForLevel(levelAfter),
    firstTry,
  };
}

export function equip(slot: Slot, id: string): void {
  store.set((p) => ({ ...p, equipped: { ...p.equipped, [slot]: id } }));
}

export function renameRobot(name: string): void {
  const clean = name.trim().slice(0, 16);
  store.set((p) => ({ ...p, robotName: clean || DEFAULT_ROBOT_NAME }));
}

export function resetProgress(): void {
  store.reset();
}

export type AreaProgress = { area: AreaId; total: number; answered: number; correct: number; stars: number };

export function progressByArea(p: Progress): AreaProgress[] {
  const rows = new Map<AreaId, AreaProgress>(
    AREAS.map((a) => [a.id, { area: a.id, total: 0, answered: 0, correct: 0, stars: 0 }]),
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
  for (const row of rows.values()) row.stars = masteryStars(row.answered, row.correct, row.total);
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

/** Everything the achievements and the robot need, computed from progress. */
export function gameStats(p: Progress): GameStats {
  const overall = overallProgress(p);
  const pct = (e: ExamResult) => (e.correct / e.questionIds.length) * 100;
  return {
    xp: p.xp,
    level: levelForXp(p.xp),
    answered: overall.answered,
    streak: streakFrom(p.days),
    exams: p.exams.length,
    bestExamPct: Math.max(0, ...p.exams.map(pct)),
    bestFullExamPct: Math.max(0, ...p.exams.filter((e) => e.questionIds.length >= 110).map(pct)),
    masteredAreas: progressByArea(p).filter((r) => r.stars === 5).length,
  };
}

/** The equipped cosmetics, falling back to the defaults for anything no longer unlocked. */
export function equippedCosmetics(p: Progress, stats: GameStats = gameStats(p)): Record<Slot, string> {
  const unlocked = unlockedCosmetics(stats);
  const out = { ...DEFAULT_EQUIPPED };
  for (const slot of Object.keys(out) as Slot[]) {
    const id = p.equipped[slot];
    if (id && unlocked.has(id)) out[slot] = id;
  }
  return out;
}
