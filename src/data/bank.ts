import { AREAS, AREA_BY_ID, type Area, type AreaId } from './areas';
import bankJson from './bank/questions.json';
import { CHAPTERS_BY_AREA, chapterForTopic, topicOrder, type Chapter } from './chapters';
import { COURSE_AREAS } from './course-areas';
import type { Bank, Question } from './types';

const bank = bankJson as Bank;

/**
 * Drafts are visible while developing so they can be checked on the phone,
 * and in a build made with EXPO_PUBLIC_INCLUDE_DRAFTS=1 (the web beta, which
 * labels itself as such). Store builds ship approved questions only.
 */
const includeDrafts = __DEV__ || process.env.EXPO_PUBLIC_INCLUDE_DRAFTS === '1';

const shipped: readonly Question[] = bank.questions.filter((q) => includeDrafts || q.status === 'approved');

export const BANK_VERSION = bank.version;

/** True when the build shows questions that have not been reviewed yet. */
export const SHOWS_DRAFTS = shipped.some((q) => q.status === 'draft');

/**
 * Study order: by chapter, then easy to hard inside the chapter, then in the
 * order the chapter lists its topics, then by id. Everything that walks an
 * area (practice, Continue, the free sample) follows this order.
 */
function studyRank(q: Question): [number, number, number, string] {
  const chapter = chapterForTopic(q.area, q.topic);
  return [chapter?.number ?? Number.MAX_SAFE_INTEGER, q.difficulty, topicOrder(q.area, q.topic), q.id];
}

function compareStudy(a: Question, b: Question): number {
  const ra = studyRank(a);
  const rb = studyRank(b);
  for (let i = 0; i < ra.length; i += 1) {
    if (ra[i] < rb[i]) return -1;
    if (ra[i] > rb[i]) return 1;
  }
  return 0;
}

const byArea: Record<AreaId, Question[]> = Object.fromEntries(AREAS.map((a) => [a.id, [] as Question[]])) as Record<
  AreaId,
  Question[]
>;
for (const q of shipped) byArea[q.area].push(q);
for (const area of AREAS) byArea[area.id].sort(compareStudy);

/** Every shipped question, area by area in study order. */
export const QUESTIONS: readonly Question[] = AREAS.flatMap((a) => byArea[a.id]);

const byId = new Map(QUESTIONS.map((q) => [q.id, q]));

/**
 * Ids of the questions that are open without Pro. In an area that is a course,
 * the whole of chapter 1 is free (lesson, practice and quiz), so the free
 * taste is a complete chapter; elsewhere it is the first `free` questions in
 * study order, which is the start of chapter 1.
 */
const freeIds = new Set<string>();
for (const area of AREAS) {
  const list = byArea[area.id];
  const firstChapter = CHAPTERS_BY_AREA[area.id][0];
  const sample = COURSE_AREAS.has(area.id)
    ? list.filter((q) => chapterForTopic(area.id, q.topic)?.id === firstChapter.id)
    : list.slice(0, area.free);
  for (const q of sample) freeIds.add(q.id);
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

/** How many questions are open without Pro. */
export const FREE_TOTAL = FREE_QUESTIONS.length;

export type AreaCount = { area: Area; count: number; free: number; chapters: number };

export function countsByArea(): AreaCount[] {
  return AREAS.map((area) => ({
    area,
    count: byArea[area.id].length,
    free: byArea[area.id].filter((q) => freeIds.has(q.id)).length,
    chapters: chaptersInArea(area.id).length,
  }));
}

export function areaOf(q: Question): Area {
  return AREA_BY_ID[q.area];
}

export type ChapterQuestions = { chapter: Chapter; questions: readonly Question[] };

const chapterLists: Partial<Record<AreaId, ChapterQuestions[]>> = {};

/** The area's chapters in teaching order, each with its questions in study order; chapters with no shipped question are left out. */
export function chaptersInArea(area: AreaId): readonly ChapterQuestions[] {
  let list = chapterLists[area];
  if (!list) {
    list = CHAPTERS_BY_AREA[area]
      .map((chapter) => ({
        chapter,
        questions: byArea[area].filter((q) => chapterForTopic(area, q.topic)?.id === chapter.id),
      }))
      .filter((c) => c.questions.length > 0);
    chapterLists[area] = list;
  }
  return list;
}

/** The chapter a question belongs to, and its place in it. */
export function chapterOf(q: Question): { chapter: Chapter; index: number; total: number } | undefined {
  const entry = chaptersInArea(q.area).find((c) => c.chapter.topics.includes(q.topic));
  if (!entry) return undefined;
  return { chapter: entry.chapter, index: entry.questions.findIndex((x) => x.id === q.id), total: entry.questions.length };
}
