import { useEffect, useSyncExternalStore } from 'react';
import { Platform } from 'react-native';

import { createStore } from '@/store/storage';

/**
 * Small, purposeful sounds: a soft tick when a lesson moves on, a rising
 * pair of notes for a right answer, a low thud for a wrong one, and in the
 * Ohm's-law playground a hum whose pitch follows the current. Everything is
 * synthesized with the Web Audio API, so there are no files to load, and all
 * of it obeys one switch in Settings. Nothing plays until the person has
 * tapped something, which is also what browsers require.
 *
 * On Android and iOS the feedback sounds are left to expo-haptics for now;
 * this module is a no-op there.
 */
type SoundPrefs = { on: boolean };

const prefs = createStore<SoundPrefs>('feprep.sound.v1', { on: true }, (raw) => {
  const r = (raw ?? {}) as Partial<SoundPrefs>;
  return { on: typeof r.on === 'boolean' ? r.on : true };
});

export function useSoundOn(): boolean {
  useEffect(() => {
    void prefs.load();
  }, []);
  return useSyncExternalStore(prefs.subscribe, () => prefs.get().on, () => true);
}

export function setSoundOn(on: boolean): void {
  prefs.set({ on });
  if (!on) hum.stop();
}

type Ctx = AudioContext;
let ctx: Ctx | null = null;

function context(): Ctx | null {
  if (Platform.OS !== 'web' || typeof window === 'undefined') return null;
  const Ctor = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return null;
  if (!ctx) ctx = new Ctor();
  if (ctx.state === 'suspended') void ctx.resume();
  return ctx;
}

function note(c: Ctx, frequency: number, start: number, length: number, peak: number, type: OscillatorType = 'sine') {
  const osc = c.createOscillator();
  const gain = c.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(frequency, start);
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(peak, start + 0.012);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
  osc.connect(gain).connect(c.destination);
  osc.start(start);
  osc.stop(start + length + 0.02);
}

export type Sound = 'correct' | 'wrong' | 'tick' | 'done';

/** Play a feedback sound, if sounds are on and the platform can. Never throws. */
export function play(kind: Sound): void {
  try {
    if (!prefs.get().on) return;
    const c = context();
    if (!c) return;
    const t = c.currentTime;
    switch (kind) {
      case 'correct':
        note(c, 660, t, 0.09, 0.08);
        note(c, 880, t + 0.09, 0.16, 0.08);
        break;
      case 'wrong':
        note(c, 180, t, 0.18, 0.09, 'triangle');
        break;
      case 'tick':
        note(c, 1200, t, 0.03, 0.035);
        break;
      case 'done':
        note(c, 523, t, 0.12, 0.07);
        note(c, 659, t + 0.12, 0.12, 0.07);
        note(c, 784, t + 0.24, 0.22, 0.08);
        break;
    }
  } catch {
    // Sound is a nicety; a missing or broken audio stack must not break a lesson.
  }
}

/** The playground hum: one oscillator kept alive while the sim is on screen, pitch and loudness following the current. */
function makeHum() {
  let osc: OscillatorNode | null = null;
  let gain: GainNode | null = null;
  let filter: BiquadFilterNode | null = null;
  const stop = () => {
    try {
      if (gain && ctx) gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.08);
      const o = osc;
      setTimeout(() => o?.stop(), 120);
    } catch {
      // see play()
    }
    osc = null;
    gain = null;
    filter = null;
  };
  const set = (amps: number) => {
    try {
      if (!prefs.get().on) return;
      const c = context();
      if (!c) return;
      if (!osc) {
        osc = c.createOscillator();
        gain = c.createGain();
        filter = c.createBiquadFilter();
        osc.type = 'sawtooth';
        filter.type = 'lowpass';
        filter.frequency.value = 600;
        gain.gain.value = 0.0001;
        osc.connect(filter).connect(gain).connect(c.destination);
        osc.start();
      }
      const t = c.currentTime;
      osc.frequency.setTargetAtTime(55 + 22 * amps, t, 0.05);
      gain!.gain.setTargetAtTime(Math.min(0.09, 0.012 + 0.009 * amps), t, 0.05);
    } catch {
      // see play()
    }
  };
  return { set, stop, get running() { return osc !== null; } };
}

export const hum = makeHum();
