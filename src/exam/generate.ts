import { AREAS, type AreaId } from '@/data/areas';
import type { Question } from '@/data/types';

/**
 * Mock exams are drawn from the areas in the exam's own proportions: each
 * area's weight is the midpoint of its official question range (for example
 * 11 to 17 for Circuit Analysis, weight 14), scaled to the exam size with the
 * largest-remainder method, then capped by how many questions the pool has.
 */

export const EXAM_SIZES = [20, 55, 110] as const;
export type ExamSize = (typeof EXAM_SIZES)[number];

/** The real exam allows 5 h 20 min for 110 questions: about 2.9 minutes each. */
const SECONDS_PER_QUESTION = (5 * 3600 + 20 * 60) / 110;

export function allowedSeconds(size: number): number {
  return Math.round((size * SECONDS_PER_QUESTION) / 60) * 60;
}

export function allocate(size: number, available: Record<AreaId, number>): Record<AreaId, number> {
  const weights = AREAS.map((a) => ({ id: a.id, w: (a.range[0] + a.range[1]) / 2 }));
  const totalWeight = weights.reduce((n, x) => n + x.w, 0);

  const exact = weights.map(({ id, w }) => ({ id, exact: (size * w) / totalWeight }));
  const counts = Object.fromEntries(AREAS.map((a) => [a.id, 0])) as Record<AreaId, number>;

  let assigned = 0;
  for (const { id, exact: e } of exact) {
    counts[id] = Math.min(Math.floor(e), available[id]);
    assigned += counts[id];
  }

  // Hand out the remainder, largest fractional part first, to areas with spare questions.
  const byRemainder = [...exact]
    .map((x) => ({ ...x, frac: x.exact - Math.floor(x.exact) }))
    .sort((a, b) => b.frac - a.frac);
  let guard = 0;
  while (assigned < size && guard < 1000) {
    let placed = false;
    for (const { id } of byRemainder) {
      if (assigned >= size) break;
      if (counts[id] < available[id]) {
        counts[id] += 1;
        assigned += 1;
        placed = true;
      }
    }
    if (!placed) break; // the pool is exhausted
    guard += 1;
  }
  return counts;
}

export function shuffle<T>(items: readonly T[], random: () => number = Math.random): T[] {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** Pick `size` questions from the pool in exam proportions, in a random order. */
export function generateExam(size: number, pool: readonly Question[], random: () => number = Math.random): Question[] {
  const byArea = Object.fromEntries(AREAS.map((a) => [a.id, [] as Question[]])) as Record<AreaId, Question[]>;
  for (const q of pool) byArea[q.area].push(q);
  const available = Object.fromEntries(AREAS.map((a) => [a.id, byArea[a.id].length])) as Record<AreaId, number>;

  const counts = allocate(Math.min(size, pool.length), available);
  const chosen: Question[] = [];
  for (const area of AREAS) {
    chosen.push(...shuffle(byArea[area.id], random).slice(0, counts[area.id]));
  }
  return shuffle(chosen, random);
}
