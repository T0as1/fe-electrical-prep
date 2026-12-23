import type { AreaId } from './areas';
import type { Figure } from './types';

/**
 * A lesson is a chain of small steps the student taps through, never a page
 * of text: an idea in a few sentences with a picture, then something to do
 * with it. The steps are authored in tools/course/<area>.py (figures drawn in
 * code, like the questions) and written to src/data/courses/<area>.json.
 */
export type IdeaStep = {
  kind: 'idea';
  /** Short label shown above the text, such as "Ohm's law". */
  title?: string;
  text: string;
  figure?: Figure;
};

/** A worked problem revealed one line at a time: the student predicts the next line before seeing it. */
export type ExampleStep = {
  kind: 'example';
  title: string;
  problem: string;
  figure?: Figure;
  /** The working, one line each. */
  lines: string[];
  /** The final answer, shown after the last line. */
  answer: string;
};

/** A quick question on what was just explained: two to four options, one line of feedback. */
export type CheckStep = {
  kind: 'check';
  prompt: string;
  figure?: Figure;
  options: string[];
  answer: number;
  explanation: string;
  /** A nudge shown before answering, on request. */
  hint?: string;
};

export type RecapStep = {
  kind: 'recap';
  title?: string;
  items: string[];
};

/** Where an idea came from: the people and the problem, told in a few sentences. */
export type StoryStep = {
  kind: 'story';
  title: string;
  /** A year or period, shown as a small badge. */
  when?: string;
  text: string;
  figure?: Figure;
};

/** A playground: an animated, interactive figure from src/learn/sims, with what to try in it. */
export type SimStep = {
  kind: 'sim';
  sim: string;
  title: string;
  /** What to do and what to notice, in Volt's words. */
  text: string;
};

export type LessonStep = IdeaStep | ExampleStep | CheckStep | RecapStep | StoryStep | SimStep;

export type Lesson = {
  area: AreaId;
  /** Chapter id from src/data/chapters.json. */
  chapter: string;
  /** One line under the lesson title: what the student will be able to do. */
  goal: string;
  /** How long it takes, roughly. */
  minutes: number;
  steps: LessonStep[];
};

export type Course = {
  area: AreaId;
  lessons: Record<string, Lesson>;
};
