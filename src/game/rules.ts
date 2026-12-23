import { AREAS, type AreaId } from '@/data/areas';

/**
 * The game layer: XP and levels, the robot's upgrade stages, daily streaks,
 * mastery stars per area, achievements and the cosmetics they unlock.
 *
 * Everything here is a pure function of the saved progress, so it can be
 * recomputed at any time and never drifts from the answers themselves.
 */

export const XP = {
  /** Any answered question. */
  answer: 10,
  /** On top, when it is right. */
  correct: 5,
  /** On top, when it is right the first time the question is seen. */
  firstTryCorrect: 10,
  /** Per question in a submitted mock exam. */
  examPerQuestion: 2,
  /** A mock exam scored at 70% or better. */
  examPass: 50,
  /** Finishing a lesson for the first time. */
  lesson: 30,
  /** Passing a chapter quiz for the first time. */
  quizPass: 40,
} as const;

/** Total XP needed to reach a level: 0, 100, 250, 450, 700, 1,000… (each step 50 more than the last). */
export function xpForLevel(level: number): number {
  return 25 * (level - 1) * (level + 2);
}

export function levelForXp(xp: number): number {
  let level = 1;
  while (xpForLevel(level + 1) <= xp) level += 1;
  return level;
}

/** Progress inside the current level, 0 to 1, plus the numbers behind it. */
export function levelProgress(xp: number): { level: number; into: number; span: number; fraction: number } {
  const level = levelForXp(xp);
  const start = xpForLevel(level);
  const end = xpForLevel(level + 1);
  return { level, into: xp - start, span: end - start, fraction: (xp - start) / (end - start) };
}

/** The robot's five builds and the level each one arrives at. */
export const STAGES = [
  { stage: 1, level: 1, name: 'Chassis', gained: 'A head, a body and a bright face. It hovers for now.' },
  { stage: 2, level: 3, name: 'Arms', gained: 'Arms, for holding the reference handbook.' },
  { stage: 3, level: 6, name: 'Antenna', gained: 'An antenna that lights up when you get one right.' },
  { stage: 4, level: 10, name: 'Legs', gained: 'Legs and a chest light. No more hovering.' },
  { stage: 5, level: 15, name: 'Thrusters', gained: 'A jet pack. Exam day is a launch.' },
] as const;

export type Stage = (typeof STAGES)[number]['stage'];

export function stageForLevel(level: number): Stage {
  let stage: Stage = 1;
  for (const s of STAGES) if (level >= s.level) stage = s.stage;
  return stage;
}

export function nextStage(level: number): (typeof STAGES)[number] | null {
  return STAGES.find((s) => s.level > level) ?? null;
}

/** Local calendar day as YYYY-MM-DD. */
export function dayKey(date = new Date()): string {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

function shiftDay(key: string, delta: number): string {
  const [y, m, d] = key.split('-').map(Number);
  return dayKey(new Date(y, m - 1, d + delta));
}

/** A day counts toward the streak once this many questions are answered in it. */
export const STREAK_MIN = 5;

export type Streak = { current: number; best: number; todayCount: number; todayDone: boolean };

export function streakFrom(days: Record<string, number>, today = dayKey()): Streak {
  const done = (k: string) => (days[k] ?? 0) >= STREAK_MIN;
  // Today may still be in progress, so the current streak may start yesterday.
  let cursor = done(today) ? today : shiftDay(today, -1);
  let current = 0;
  while (done(cursor)) {
    current += 1;
    cursor = shiftDay(cursor, -1);
  }
  // Best streak over every recorded day.
  const keys = Object.keys(days).filter(done).sort();
  let best = 0;
  let run = 0;
  let prev: string | null = null;
  for (const k of keys) {
    run = prev && shiftDay(prev, 1) === k ? run + 1 : 1;
    best = Math.max(best, run);
    prev = k;
  }
  return { current, best: Math.max(best, current), todayCount: days[today] ?? 0, todayDone: done(today) };
}

/** The last `n` days, oldest first, with whether each one was a streak day. */
export function recentDays(
  days: Record<string, number>,
  n = 14,
  today = dayKey(),
): { key: string; count: number; done: boolean }[] {
  const out = [];
  for (let i = n - 1; i >= 0; i--) {
    const key = shiftDay(today, -i);
    const count = days[key] ?? 0;
    out.push({ key, count, done: count >= STREAK_MIN });
  }
  return out;
}

/**
 * Mastery stars for an area, 0 to 5, from how much of it has been answered
 * and how accurately. Five stars means the whole area answered at 80% or better.
 */
export function masteryStars(answered: number, correct: number, total: number): number {
  if (total === 0 || answered === 0) return 0;
  const coverage = answered / total;
  const accuracy = correct / answered;
  if (coverage >= 1 && accuracy >= 0.8) return 5;
  if (coverage >= 0.75 && accuracy >= 0.7) return 4;
  if (coverage >= 0.5 && accuracy >= 0.6) return 3;
  if (coverage >= 0.25 && accuracy >= 0.5) return 2;
  return 1;
}

export type Slot = 'color' | 'hat' | 'face' | 'accessory';

export type Cosmetic = {
  id: string;
  slot: Slot;
  name: string;
  /** Achievement id, or null when owned from the start. */ unlockedBy: string | null;
};

export const COSMETICS: readonly Cosmetic[] = [
  { id: 'steel', slot: 'color', name: 'Steel', unlockedBy: null },
  { id: 'mint', slot: 'color', name: 'Mint', unlockedBy: 'first-answer' },
  { id: 'violet', slot: 'color', name: 'Violet', unlockedBy: 'level-5' },
  { id: 'gold', slot: 'color', name: 'Gold', unlockedBy: 'streak-7' },
  { id: 'crimson', slot: 'color', name: 'Crimson', unlockedBy: 'master-5' },
  { id: 'aurora', slot: 'color', name: 'Aurora', unlockedBy: 'master-all' },
  { id: 'none-hat', slot: 'hat', name: 'No hat', unlockedBy: null },
  { id: 'cap', slot: 'hat', name: 'Cap', unlockedBy: 'streak-3' },
  { id: 'grad', slot: 'hat', name: 'Mortarboard', unlockedBy: 'exam-pass' },
  { id: 'hardhat', slot: 'hat', name: 'Hard hat', unlockedBy: 'level-10' },
  { id: 'crown', slot: 'hat', name: 'Crown', unlockedBy: 'exam-full-pass' },
  { id: 'standard', slot: 'face', name: 'Standard', unlockedBy: null },
  { id: 'visor', slot: 'face', name: 'Visor', unlockedBy: 'exam-first' },
  { id: 'happy', slot: 'face', name: 'Happy', unlockedBy: 'answers-50' },
  { id: 'shades', slot: 'face', name: 'Shades', unlockedBy: 'master-1' },
  { id: 'none-acc', slot: 'accessory', name: 'Nothing', unlockedBy: null },
  { id: 'scarf', slot: 'accessory', name: 'Scarf', unlockedBy: 'answers-100' },
  { id: 'badge', slot: 'accessory', name: 'Star badge', unlockedBy: 'exam-5' },
  { id: 'cape', slot: 'accessory', name: 'Cape', unlockedBy: 'streak-30' },
  { id: 'halo', slot: 'accessory', name: 'Halo', unlockedBy: 'level-15' },
];

export const DEFAULT_EQUIPPED: Record<Slot, string> = {
  color: 'steel',
  hat: 'none-hat',
  face: 'standard',
  accessory: 'none-acc',
};

/** What the achievement checks look at. Computed once from progress by the store. */
export type GameStats = {
  xp: number;
  level: number;
  answered: number;
  streak: Streak;
  exams: number;
  bestExamPct: number;
  bestFullExamPct: number;
  masteredAreas: number;
};

export type Achievement = {
  id: string;
  title: string;
  description: string;
  /** 0 to 1 toward unlocking; 1 means unlocked. */
  progress: (s: GameStats) => number;
};

const ratio = (n: number, d: number) => Math.min(1, n / d);

export const ACHIEVEMENTS: readonly Achievement[] = [
  {
    id: 'first-answer',
    title: 'First spark',
    description: 'Answer your first question.',
    progress: (s) => ratio(s.answered, 1),
  },
  { id: 'answers-50', title: 'Warmed up', description: 'Answer 50 questions.', progress: (s) => ratio(s.answered, 50) },
  {
    id: 'answers-100',
    title: 'Century',
    description: 'Answer 100 questions.',
    progress: (s) => ratio(s.answered, 100),
  },
  {
    id: 'streak-3',
    title: 'Three days running',
    description: `Practise ${STREAK_MIN}+ questions a day for 3 days in a row.`,
    progress: (s) => ratio(s.streak.best, 3),
  },
  { id: 'streak-7', title: 'One week', description: 'A 7-day streak.', progress: (s) => ratio(s.streak.best, 7) },
  { id: 'streak-30', title: 'One month', description: 'A 30-day streak.', progress: (s) => ratio(s.streak.best, 30) },
  { id: 'level-5', title: 'Level 5', description: 'Reach level 5.', progress: (s) => ratio(s.level, 5) },
  { id: 'level-10', title: 'Level 10', description: 'Reach level 10.', progress: (s) => ratio(s.level, 10) },
  { id: 'level-15', title: 'Level 15', description: 'Reach level 15.', progress: (s) => ratio(s.level, 15) },
  {
    id: 'exam-first',
    title: 'Under the clock',
    description: 'Finish a mock exam.',
    progress: (s) => ratio(s.exams, 1),
  },
  { id: 'exam-5', title: 'Exam regular', description: 'Finish 5 mock exams.', progress: (s) => ratio(s.exams, 5) },
  {
    id: 'exam-pass',
    title: 'Passing score',
    description: 'Score 70% or better on a mock exam.',
    progress: (s) => ratio(s.bestExamPct, 70),
  },
  {
    id: 'exam-full-pass',
    title: 'The real thing',
    description: 'Score 70% or better on a 110-question exam.',
    progress: (s) => ratio(s.bestFullExamPct, 70),
  },
  {
    id: 'master-1',
    title: 'Five stars',
    description: 'Master one area (every question answered, 80% right).',
    progress: (s) => ratio(s.masteredAreas, 1),
  },
  {
    id: 'master-5',
    title: 'Five areas',
    description: 'Master five areas.',
    progress: (s) => ratio(s.masteredAreas, 5),
  },
  {
    id: 'master-all',
    title: 'Everything',
    description: `Master all ${AREAS.length} areas.`,
    progress: (s) => ratio(s.masteredAreas, AREAS.length),
  },
];

export function unlockedCosmetics(stats: GameStats): Set<string> {
  const unlockedAchievements = new Set(ACHIEVEMENTS.filter((a) => a.progress(stats) >= 1).map((a) => a.id));
  return new Set(
    COSMETICS.filter((c) => c.unlockedBy === null || unlockedAchievements.has(c.unlockedBy)).map((c) => c.id),
  );
}

export function cosmeticById(id: string): Cosmetic | undefined {
  return COSMETICS.find((c) => c.id === id);
}

export const AREA_IDS: readonly AreaId[] = AREAS.map((a) => a.id);
