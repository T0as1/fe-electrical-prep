import { useEffect, useSyncExternalStore } from 'react';

import { AREAS, type AreaId } from '@/data/areas';
import { FREE_QUESTIONS, QUESTIONS, questionById } from '@/data/bank';
import { allocate, shuffle } from '@/exam/generate';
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

/**
 * The last answer given to a question in practice, plus what spaced review
 * needs: `box` is the Leitner box (0 after a miss, up one after each hit),
 * `due` the local day it comes up for review again, `tries` how many times
 * it has been answered, `secs` how long the last answer took.
 */
export type Answer = {
  picked: 0 | 1 | 2 | 3;
  correct: boolean;
  at: string;
  box?: number;
  due?: string;
  tries?: number;
  secs?: number;
};

/** Days until a question is due again, by the box it lands in. */
export const REVIEW_INTERVALS = [1, 3, 7, 14, 30, 60] as const;
export const DAILY_SIZE = 10;

/** The day's fixed set of questions, drawn once and kept so it does not shift under the user. */
export type Daily = { date: string; ids: string[] };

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

/** Where a student got to in a lesson: the furthest step reached (for finding where people stop) and whether it was finished. */
export type LessonRecord = { step: number; total: number; done?: boolean; doneAt?: string };

/** A chapter quiz's history: the best score and whether the chapter has been passed. */
export type QuizRecord = { best: number; of: number; attempts: number; passedAt?: string };

export type CourseProgress = {
  /** By chapter id. */
  quizzes: Record<string, QuizRecord>;
};

export type Progress = {
  answers: Record<string, Answer>;
  exams: ExamResult[];
  /** By "area/chapter". */
  lessons: Record<string, LessonRecord>;
  courses: Partial<Record<AreaId, CourseProgress>>;
  /** Total XP ever earned. */
  xp: number;
  /** Questions answered per local day, YYYY-MM-DD, for streaks. */
  days: Record<string, number>;
  /** The cosmetic equipped in each slot of the robot. */
  equipped: Record<Slot, string>;
  robotName: string;
  daily?: Daily;
};

export const DEFAULT_ROBOT_NAME = 'Volt';

const EMPTY: Progress = {
  answers: {},
  exams: [],
  lessons: {},
  courses: {},
  xp: 0,
  days: {},
  equipped: { ...DEFAULT_EQUIPPED },
  robotName: DEFAULT_ROBOT_NAME,
};

/** Shapes whatever was saved (by any earlier version of the app) into a full Progress. */
export function normalizeProgress(raw: unknown): Progress {
  const r = (raw ?? {}) as Partial<Progress>;
  const answers = r.answers && typeof r.answers === 'object' ? r.answers : {};
  const exams = Array.isArray(r.exams) ? r.exams : [];
  const daily =
    r.daily && typeof r.daily === 'object' && typeof r.daily.date === 'string' && Array.isArray(r.daily.ids)
      ? { date: r.daily.date, ids: r.daily.ids.filter((id) => typeof id === 'string') }
      : undefined;
  return {
    answers,
    exams,
    lessons: r.lessons && typeof r.lessons === 'object' ? r.lessons : {},
    courses: r.courses && typeof r.courses === 'object' ? r.courses : {},
    // Progress saved before the game layer existed gets XP for what it already holds.
    xp: typeof r.xp === 'number' ? r.xp : backfillXp(answers, exams),
    days: r.days && typeof r.days === 'object' ? r.days : backfillDays(answers, exams),
    equipped: { ...DEFAULT_EQUIPPED, ...(r.equipped && typeof r.equipped === 'object' ? r.equipped : {}) },
    robotName: typeof r.robotName === 'string' && r.robotName.trim() ? r.robotName : DEFAULT_ROBOT_NAME,
    ...(daily ? { daily } : {}),
  };
}

const store = createStore<Progress>('feprep.progress.v1', EMPTY, normalizeProgress);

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

export function recordAnswer(questionId: string, picked: 0 | 1 | 2 | 3, secs?: number): Gain | null {
  const q = questionById(questionId);
  if (!q) return null;
  const before = store.get();
  const correct = picked === q.answer;
  const previous = before.answers[questionId];
  const firstTry = !previous;
  const gained = XP.answer + (correct ? XP.correct : 0) + (correct && firstTry ? XP.firstTryCorrect : 0);
  const box = correct ? Math.min(REVIEW_INTERVALS.length - 1, (previous?.box ?? 0) + 1) : 0;
  const answer: Answer = {
    picked,
    correct,
    at: new Date().toISOString(),
    box,
    due: shiftDays(dayKey(), REVIEW_INTERVALS[box]),
    tries: (previous?.tries ?? 0) + 1,
    ...(secs !== undefined ? { secs: Math.round(secs) } : {}),
  };
  store.set((p) => bump({ ...p, answers: { ...p.answers, [questionId]: answer } }, gained, 1));
  return gainBetween(before.xp, before.xp + gained, firstTry);
}

export function lessonKey(area: AreaId, chapter: string): string {
  return `${area}/${chapter}`;
}

/** Remember the furthest step reached in a lesson, so the beta shows where people stop. */
export function recordLessonStep(area: AreaId, chapter: string, step: number, total: number): void {
  const key = lessonKey(area, chapter);
  store.set((p) => {
    const prev = p.lessons[key];
    if (prev && prev.step >= step && prev.total === total) return p;
    return { ...p, lessons: { ...p.lessons, [key]: { ...prev, step: Math.max(step, prev?.step ?? 0), total } } };
  });
}

/** Finishing a lesson earns XP the first time only; the record keeps the date. */
export function completeLesson(area: AreaId, chapter: string, total: number): Gain | null {
  const key = lessonKey(area, chapter);
  const before = store.get();
  const already = before.lessons[key]?.done === true;
  const gained = already ? 0 : XP.lesson;
  store.set((p) => {
    const prev = p.lessons[key];
    const record: LessonRecord = { step: total, total, done: true, doneAt: prev?.doneAt ?? new Date().toISOString() };
    return bump({ ...p, lessons: { ...p.lessons, [key]: record } }, gained, 0);
  });
  return already ? null : gainBetween(before.xp, before.xp + gained, false);
}

/** How many right answers pass a quiz: at most one wrong on a short quiz, 70% on a longer one. */
export function quizPassMark(of: number): number {
  return of <= 6 ? Math.max(1, of - 1) : Math.ceil(0.7 * of);
}

/** Record a chapter quiz. The questions themselves were recorded one by one as answers; this keeps the score and awards the pass bonus once. */
export function recordQuiz(area: AreaId, chapter: string, correct: number, of: number): { passed: boolean; gain: Gain | null } {
  const passed = correct >= quizPassMark(of);
  const before = store.get();
  const prev = before.courses[area]?.quizzes[chapter];
  const firstPass = passed && !prev?.passedAt;
  const gained = firstPass ? XP.quizPass : 0;
  store.set((p) => {
    const course = p.courses[area] ?? { quizzes: {} };
    const old = course.quizzes[chapter];
    const record: QuizRecord = {
      best: Math.max(correct, old?.best ?? 0),
      of,
      attempts: (old?.attempts ?? 0) + 1,
      ...(old?.passedAt || passed ? { passedAt: old?.passedAt ?? new Date().toISOString() } : {}),
    };
    return bump({ ...p, courses: { ...p.courses, [area]: { ...course, quizzes: { ...course.quizzes, [chapter]: record } } } }, gained, 0);
  });
  return { passed, gain: firstPass ? gainBetween(before.xp, before.xp + gained, false) : null };
}

function shiftDays(key: string, delta: number): string {
  const [y, m, d] = key.split('-').map(Number);
  return dayKey(new Date(y, m - 1, d + delta));
}

/** When an old answer (saved before review existed) is due: misses now, hits a week after they were given. */
function dueOf(a: Answer): string {
  if (a.due) return a.due;
  return a.correct ? shiftDays(dayKey(new Date(a.at)), 7) : dayKey(new Date(a.at));
}

/**
 * Questions due for spaced review today, misses first, then the longest
 * overdue. Only open (free or Pro) questions are offered.
 */
export function dueReviews(p: Progress, pro: boolean, today = dayKey()): string[] {
  const due: { id: string; key: string; miss: boolean }[] = [];
  for (const [id, a] of Object.entries(p.answers)) {
    const q = questionById(id);
    if (!q) continue;
    if (!pro && !FREE_QUESTIONS.some((f) => f.id === id)) continue;
    const key = dueOf(a);
    if (key <= today) due.push({ id, key, miss: !a.correct });
  }
  due.sort((x, y) => Number(y.miss) - Number(x.miss) || x.key.localeCompare(y.key));
  return due.map((d) => d.id);
}

/**
 * Today's fixed mix: DAILY_SIZE questions in exam proportions, preferring
 * ones never answered, then the least recently answered. Drawn once per day
 * and kept in progress so it stays the same all day.
 */
export function dailyMix(p: Progress, pro: boolean, today = dayKey()): string[] {
  if (p.daily?.date === today && p.daily.ids.length > 0) return p.daily.ids;
  const pool = pro ? QUESTIONS : FREE_QUESTIONS;
  const seed = Number(today.replace(/-/g, '')) % 2147483647;
  let state = seed || 1;
  const random = () => {
    state = (state * 48271) % 2147483647;
    return state / 2147483647;
  };
  const byArea = new Map<AreaId, string[]>();
  for (const q of pool) byArea.set(q.area, [...(byArea.get(q.area) ?? []), q.id]);
  const rank = (id: string) => {
    const a = p.answers[id];
    return a ? a.at : '';
  };
  const available = Object.fromEntries(AREAS.map((a) => [a.id, byArea.get(a.id)?.length ?? 0])) as Record<AreaId, number>;
  const counts = allocate(Math.min(DAILY_SIZE, pool.length), available);
  const ids: string[] = [];
  for (const area of AREAS) {
    const want = counts[area.id] ?? 0;
    if (!want) continue;
    // Never answered first (shuffled), then least recently answered.
    const candidates = shuffle(byArea.get(area.id) ?? [], random).sort((x, y) => rank(x).localeCompare(rank(y)));
    ids.push(...candidates.slice(0, want));
  }
  return shuffle(ids, random);
}

/** Keep today's mix so it stays the same all day (and across the free/Pro switch). */
export function rememberDaily(today: string, ids: string[]): void {
  store.set((cur) => (cur.daily?.date === today ? cur : { ...cur, daily: { date: today, ids } }));
}

/** Today's mix, drawn once and remembered. */
export function useDailyMix(p: Progress, pro: boolean): string[] {
  const today = dayKey();
  const saved = p.daily?.date === today && p.daily.ids.length > 0 ? p.daily.ids : null;
  const ids = saved ?? dailyMix(p, pro, today);
  const loaded = useProgressLoaded();
  useEffect(() => {
    if (loaded && !saved) rememberDaily(today, ids);
  }, [loaded, saved, today, ids]);
  return ids;
}

/** How much of today's mix is done: answered since the day began. */
export function dailyDone(p: Progress, ids: readonly string[], today = dayKey()): number {
  return ids.filter((id) => {
    const a = p.answers[id];
    return a && dayKey(new Date(a.at)) === today;
  }).length;
}

/** Average seconds per answered question where it was timed, or null. */
export function averagePace(p: Progress): number | null {
  const timed = Object.values(p.answers).filter((a) => typeof a.secs === 'number' && a.secs > 0 && a.secs < 1800);
  if (timed.length < 3) return null;
  return timed.reduce((n, a) => n + (a.secs ?? 0), 0) / timed.length;
}

/** Areas with the lowest accuracy among those practised enough to judge. */
export function weakestAreas(p: Progress, minAnswered = 3, count = 3): AreaProgress[] {
  return progressByArea(p)
    .filter((r) => r.answered >= minAnswered)
    .sort((x, y) => x.correct / x.answered - y.correct / y.answered)
    .slice(0, count);
}

const TRANSFER_PREFIX = 'FEPREP1.';

/** Progress as a code the user can paste into another device. */
export function exportProgress(): string {
  const json = JSON.stringify(store.get());
  const bytes = new TextEncoder().encode(json);
  let binary = '';
  for (const b of bytes) binary += String.fromCharCode(b);
  return TRANSFER_PREFIX + btoa(binary);
}

/** Replace this device's progress with a transfer code; false if the code is not one of ours. */
export function importProgress(code: string): boolean {
  const trimmed = code.trim();
  if (!trimmed.startsWith(TRANSFER_PREFIX)) return false;
  try {
    const binary = atob(trimmed.slice(TRANSFER_PREFIX.length));
    const bytes = Uint8Array.from(binary, (c) => c.charCodeAt(0));
    const parsed: unknown = JSON.parse(new TextDecoder().decode(bytes));
    if (!parsed || typeof parsed !== 'object' || !('answers' in parsed)) return false;
    store.set(normalizeProgress(parsed));
    return true;
  } catch {
    return false;
  }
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
