import * as Speech from 'expo-speech';
import { useSyncExternalStore } from 'react';

/**
 * "Listen": the device reads a lesson step aloud. On the web this is the
 * browser's own speech synthesis, on the phone the system voice. Only one
 * step speaks at a time; tapping Listen on a speaking step stops it.
 */
let speakingKey: string | null = null;
const listeners = new Set<() => void>();
const notify = () => listeners.forEach((l) => l());

/** Text that reads well aloud: notation such as V_DS or x^2 is spoken, not spelled. */
function spoken(text: string): string {
  return text
    .replace(/_\{([^}]*)\}/g, ' $1')
    .replace(/_([A-Za-z0-9]+)/g, ' $1')
    .replace(/\^\{([^}]*)\}/g, ' to the power $1')
    .replace(/\^\(([^)]*)\)/g, ' to the power $1')
    .replace(/\^2/g, ' squared')
    .replace(/\^3/g, ' cubed')
    .replace(/²/g, ' squared')
    .replace(/³/g, ' cubed')
    .replace(/Ω/g, ' ohms')
    .replace(/µ/g, ' micro')
    .replace(/×/g, ' times ')
    .replace(/÷/g, ' divided by ')
    .replace(/−/g, ' minus ')
    .replace(/√/g, ' square root of ')
    .replace(/∠/g, ' at an angle of ')
    .replace(/≈/g, ' about ')
    .replace(/\bI\b = \bV\b\/R/g, 'I equals V over R')
    .replace(/\s+/g, ' ')
    .trim();
}

export function speak(key: string, text: string): void {
  try {
    if (speakingKey === key) {
      void Speech.stop();
      speakingKey = null;
      notify();
      return;
    }
    void Speech.stop();
    speakingKey = key;
    notify();
    Speech.speak(spoken(text), {
      language: 'en-US',
      rate: 0.95,
      onDone: () => {
        if (speakingKey === key) {
          speakingKey = null;
          notify();
        }
      },
      onStopped: () => {
        if (speakingKey === key) {
          speakingKey = null;
          notify();
        }
      },
      onError: () => {
        speakingKey = null;
        notify();
      },
    });
  } catch {
    speakingKey = null;
    notify();
  }
}

export function stopSpeaking(): void {
  try {
    void Speech.stop();
  } catch {
    // nothing to stop
  }
  speakingKey = null;
  notify();
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

/** Whether the step with this key is being read aloud right now. */
export function useSpeaking(key: string): boolean {
  return useSyncExternalStore(
    subscribe,
    () => speakingKey === key,
    () => false,
  );
}
