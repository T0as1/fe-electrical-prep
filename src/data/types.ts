import type { AreaId } from './areas';

/**
 * One practice question. Every question in the bank is original: written from
 * a topic on the official list, with its own setting and numbers, and an
 * explanation in our own words. Nothing is copied from any exam, practice
 * exam or textbook.
 *
 * Text is plain Unicode (Ω, µ, √, ², j), one paragraph per field. Keep the
 * stem under about 60 words and each option on one line.
 */
/** A diagram shown above the stem: circuit, logic, plot or block diagram, as an SVG string drawn in code. */
export type Figure = {
  svg: string;
  width: number;
  height: number;
  /** What the figure shows, for screen readers. */
  alt: string;
};

export type Question = {
  /** `<area>-<3 digits>`, unique and never reused once published. */
  id: string;
  area: AreaId;
  /** Sub-topic in the official list, for example "complex numbers". */
  topic: string;
  stem: string;
  figure?: Figure;
  /** Exactly four, shown in this order as A to D. */
  options: [string, string, string, string];
  /** Index into `options`: 0 for A, 1 for B, 2 for C, 3 for D. */
  answer: 0 | 1 | 2 | 3;
  /** The worked solution, including why the tempting wrong options are wrong. */
  explanation: string;
  /** Where to look in the FE Reference Handbook, by topic (never by page). */
  handbook: string;
  /** 1 easy, 2 exam level, 3 harder than the exam. */
  difficulty: 1 | 2 | 3;
  /** Drafts are visible in development builds only. */
  status: 'draft' | 'approved';
  /** Who approved it and when (ISO date), filled in at review. */
  reviewedBy?: string;
  reviewedOn?: string;
};

export type Bank = {
  /** Bumped whenever a published question changes. */
  version: number;
  questions: Question[];
};
