import type { AreaId } from './areas';

/** Areas that have a course file in src/data/courses; kept here so the bank loader can free their first chapter without importing the lessons. */
export const COURSE_AREAS: ReadonlySet<AreaId> = new Set<AreaId>(['circuits']);
