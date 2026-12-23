import areasJson from './areas.json';

/**
 * The 17 knowledge areas of the FE Electrical and Computer exam, in the order
 * of the official specification (effective July 2020), with the official
 * number-of-questions range per area and our bank targets.
 *
 * The data lives in areas.json so that scripts/validate-bank.mjs reads the
 * same list. `launch` is the size of the bank on launch day (300 questions in
 * total), `month3` the size at the end of month 3 (600 in total): three and
 * six times the lower end of the official range, so the bank is weighted the
 * way the exam is. `free` is how many of the area's questions (the first ones
 * in study order, which is the start of chapter 1) are open without Pro; the
 * free counts add up to 30. `section` groups the areas on the Learn screen.
 */
export type AreaId =
  | 'math'
  | 'prob'
  | 'ethics'
  | 'econ'
  | 'materials'
  | 'circuits'
  | 'linear'
  | 'signal'
  | 'electronics'
  | 'power'
  | 'em'
  | 'controls'
  | 'comms'
  | 'networks'
  | 'digital'
  | 'computer'
  | 'software';

export type Area = {
  id: AreaId;
  /** Order in the official specification, 1 to 17. */
  number: number;
  name: string;
  /** Official range of questions on the exam, lower and upper bound. */
  range: [number, number];
  launch: number;
  month3: number;
  /** Questions in this area that are free to practise. */
  free: number;
  /** The part of the Learn screen the area is listed under. */
  section: SectionId;
};

export type SectionId = 'foundations' | 'circuits' | 'power' | 'computing';

export type Section = { id: SectionId; title: string; blurb: string };

/** The 17 areas grouped the way the exam specification runs, for the Learn screen. */
export const SECTIONS: readonly Section[] = [
  { id: 'foundations', title: 'Foundations', blurb: 'Mathematics, statistics, ethics, economics and materials.' },
  { id: 'circuits', title: 'Circuits and signals', blurb: 'Circuit analysis, linear systems, signal processing and electronics.' },
  { id: 'power', title: 'Power, fields and control', blurb: 'Power systems, electromagnetics, control systems and communications.' },
  { id: 'computing', title: 'Computing', blurb: 'Networks, digital systems, computer systems and software engineering.' },
];

export const AREAS: readonly Area[] = areasJson as Area[];

export const AREA_BY_ID: Readonly<Record<AreaId, Area>> = Object.fromEntries(AREAS.map((a) => [a.id, a])) as Record<
  AreaId,
  Area
>;

export const LAUNCH_TOTAL = AREAS.reduce((n, a) => n + a.launch, 0);
export const MONTH3_TOTAL = AREAS.reduce((n, a) => n + a.month3, 0);
export const FREE_TOTAL = AREAS.reduce((n, a) => n + a.free, 0);
