import { AREAS, AREA_BY_ID, type Area, type AreaId } from './areas';
import bankJson from './bank/questions.json';
import type { Bank, Question } from './types';

const bank = bankJson as Bank;

/**
 * Drafts are visible while developing so they can be checked on the phone,
 * and in a build made with EXPO_PUBLIC_INCLUDE_DRAFTS=1 (the web beta, which
 * labels itself as such). Store builds ship approved questions only.
 */
const includeDrafts = __DEV__ || process.env.EXPO_PUBLIC_INCLUDE_DRAFTS === '1';

export const QUESTIONS: readonly Question[] = bank.questions.filter((q) => includeDrafts || q.status === 'approved');

export const BANK_VERSION = bank.version;

/** True when the build shows questions that have not been reviewed yet. */
export const SHOWS_DRAFTS = QUESTIONS.some((q) => q.status === 'draft');

const byArea: Record<AreaId, Question[]> = Object.fromEntries(AREAS.map((a) => [a.id, [] as Question[]])) as Record<
  AreaId,
  Question[]
>;
for (const q of QUESTIONS) byArea[q.area].push(q);

const byId = new Map(QUESTIONS.map((q) => [q.id, q]));

/** Ids of the questions that are open without Pro: the first `free` of each area. */
const freeIds = new Set<string>();
for (const area of AREAS) {
  for (const q of byArea[area.id].slice(0, area.free)) freeIds.add(q.id);
}

export function questionsInArea(area: AreaId): readonly Question[] {
  return byArea[area];
}

export function questionById(id: string): Question | undefined {
  return byId.get(id);
}

export function isFreeQuestion(id: string): boolean {
  return freeIds.has(id);
}

export const FREE_QUESTIONS: readonly Question[] = QUESTIONS.filter((q) => freeIds.has(q.id));

export type AreaCount = { area: Area; count: number; free: number };

export function countsByArea(): AreaCount[] {
  return AREAS.map((area) => ({
    area,
    count: byArea[area.id].length,
    free: Math.min(area.free, byArea[area.id].length),
  }));
}

export function areaOf(q: Question): Area {
  return AREA_BY_ID[q.area];
}
