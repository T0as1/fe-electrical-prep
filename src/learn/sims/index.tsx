import type { ComponentType } from 'react';

import { KclSim } from './KclSim';
import { KvlSim } from './KvlSim';
import { OhmSim } from './OhmSim';

/** The playgrounds a lesson can mount, by the id used in src/data/courses/*.json. */
export const SIMS: Record<string, ComponentType> = {
  ohm: OhmSim,
  kcl: KclSim,
  kvl: KvlSim,
};

export type SimId = keyof typeof SIMS;
