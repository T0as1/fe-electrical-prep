import type { AreaId } from './areas';
import { CHAPTERS_BY_AREA, type Chapter } from './chapters';
import circuits from './courses/circuits.json';
import type { Course, Lesson } from './lessons';

/**
 * The courses: an area becomes a course once its chapters have lessons. Each
 * JSON file is written by tools/course/<area>.py. Areas without a file are
 * practice-only until their course is written.
 */
const COURSES: Partial<Record<AreaId, Course>> = {
  circuits: circuits as Course,
};

export function courseFor(area: AreaId): Course | undefined {
  return COURSES[area];
}

export function lessonFor(area: AreaId, chapter: string): Lesson | undefined {
  return COURSES[area]?.lessons[chapter];
}

/** Every lesson there is, for pre-rendering. */
export function allLessons(): { area: AreaId; chapter: string }[] {
  const out: { area: AreaId; chapter: string }[] = [];
  for (const [area, course] of Object.entries(COURSES)) {
    if (!course) continue;
    for (const chapter of Object.keys(course.lessons)) out.push({ area: area as AreaId, chapter });
  }
  return out;
}

/** The chapter record a lesson belongs to. */
export function chapterRecord(area: AreaId, chapter: string): Chapter | undefined {
  return CHAPTERS_BY_AREA[area].find((c) => c.id === chapter);
}

/** Number of steps a student has to pass through, for the progress bar and the drop-off record. */
export function lessonLength(lesson: Lesson): number {
  return lesson.steps.length;
}
