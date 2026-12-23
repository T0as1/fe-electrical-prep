import { AREAS, type Area, type AreaId } from './areas';
import bankJson from './bank/questions.json';
import type { Bank, Question } from './types';

const bank = bankJson as Bank;

/**
 * Drafts are visible while developing so they can be checked on the phone.
 * Production builds ship approved questions only.
 */
const includeDrafts = __DEV__;

export const QUESTIONS: readonly Question[] = bank.questions.filter(
  (q) => includeDrafts || q.status === 'approved',
);

export const BANK_VERSION = bank.version;

export function questionsInArea(area: AreaId): Question[] {
  return QUESTIONS.filter((q) => q.area === area);
}

export function questionById(id: string): Question | undefined {
  return QUESTIONS.find((q) => q.id === id);
}

export type AreaCount = { area: Area; count: number };

export function countsByArea(): AreaCount[] {
  return AREAS.map((area) => ({
    area,
    count: QUESTIONS.filter((q) => q.area === area.id).length,
  }));
}
