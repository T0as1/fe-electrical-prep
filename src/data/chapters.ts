import type { AreaId } from './areas';
import chaptersJson from './chapters.json';

/**
 * Every area is split into chapters in teaching order, the way a course on
 * the subject would run (laws before analysis methods, phasors before AC
 * power, and so on). A chapter is a list of question topics; a question
 * belongs to the chapter that lists its `topic`. The validator checks that
 * every topic in the bank belongs to exactly one chapter of its area, so a
 * new question with a new topic has to be placed before it can ship.
 *
 * Inside a chapter, questions are ordered easy to hard (see bank.ts).
 */
export type Chapter = {
  /** Unique within the area, stable once published. */
  id: string;
  area: AreaId;
  /** 1-based position in the area. */
  number: number;
  title: string;
  topics: readonly string[];
};

type ChapterJson = { id: string; title: string; topics: string[] };

const raw = chaptersJson as Record<AreaId, ChapterJson[]>;

export const CHAPTERS_BY_AREA: Readonly<Record<AreaId, readonly Chapter[]>> = Object.fromEntries(
  Object.entries(raw).map(([area, list]) => [
    area,
    list.map((c, i) => ({ id: c.id, area: area as AreaId, number: i + 1, title: c.title, topics: c.topics })),
  ]),
) as unknown as Record<AreaId, readonly Chapter[]>;

const chapterByTopic = new Map<string, Chapter>();
const topicRank = new Map<string, number>();
for (const chapters of Object.values(CHAPTERS_BY_AREA)) {
  for (const chapter of chapters) {
    chapter.topics.forEach((topic, i) => {
      chapterByTopic.set(`${chapter.area}:${topic}`, chapter);
      topicRank.set(`${chapter.area}:${topic}`, i);
    });
  }
}

/** The chapter that holds a topic of an area; undefined for an unplaced topic (which the validator rejects). */
export function chapterForTopic(area: AreaId, topic: string): Chapter | undefined {
  return chapterByTopic.get(`${area}:${topic}`);
}

/** Position of a topic within its chapter's list, the order the chapter teaches them in. */
export function topicOrder(area: AreaId, topic: string): number {
  return topicRank.get(`${area}:${topic}`) ?? Number.MAX_SAFE_INTEGER;
}

export const CHAPTER_TOTAL = Object.values(CHAPTERS_BY_AREA).reduce((n, list) => n + list.length, 0);
