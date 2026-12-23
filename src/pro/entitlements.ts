import { useEffect, useSyncExternalStore } from 'react';

import { createStore } from '@/store/storage';
import config from './config.json';

/**
 * Who may see what.
 *
 * Free: the first few questions of every area (30 in all) and the 20-question
 * mini exam drawn from them. Pro: the whole bank and exams of any size.
 *
 * On the web, Pro is a license key bought through Polar (the merchant of
 * record, which handles payment and sales tax). The key is checked against
 * Polar's public validation endpoint, which needs no secret, so the app has
 * no server of its own. The result is cached on the device and re-checked
 * about once a day; a device that is offline keeps Pro for a grace period
 * after its last successful check.
 *
 * The store builds will add Google Play and App Store purchases through
 * RevenueCat; `storeEntitlement()` is where that check plugs in.
 */

export const PRO_CONFIG = config;

export const POLAR_VALIDATE_URL = 'https://api.polar.sh/v1/customer-portal/license-keys/validate';

/** Hours between re-checks of a saved key, and days a device may stay offline and keep Pro. */
const RECHECK_HOURS = 24;
const OFFLINE_GRACE_DAYS = 14;

export type ProState = {
  licenseKey: string | null;
  /** From Polar; null means the key does not expire (a subscription is revoked instead). */
  expiresAt: string | null;
  /** When the key last passed validation. */
  validatedAt: string | null;
};

const EMPTY: ProState = { licenseKey: null, expiresAt: null, validatedAt: null };

const store = createStore<ProState>('feprep.pro.v1', EMPTY, (raw) => {
  const r = (raw ?? {}) as Partial<ProState>;
  return {
    licenseKey: typeof r.licenseKey === 'string' ? r.licenseKey : null,
    expiresAt: typeof r.expiresAt === 'string' ? r.expiresAt : null,
    validatedAt: typeof r.validatedAt === 'string' ? r.validatedAt : null,
  };
});

export function isSaleConfigured(): boolean {
  return config.polarOrganizationId.length > 0;
}

export function isPro(state: ProState, now = Date.now()): boolean {
  if (!state.licenseKey || !state.validatedAt) return false;
  if (state.expiresAt && Date.parse(state.expiresAt) < now) return false;
  const sinceCheck = now - Date.parse(state.validatedAt);
  return sinceCheck < OFFLINE_GRACE_DAYS * 24 * 3600 * 1000;
}

export type ValidationResult =
  | { ok: true; expiresAt: string | null }
  | { ok: false; reason: 'invalid' | 'network' | 'unconfigured'; detail?: string };

/** Ask Polar whether a key is granted and unexpired. Safe to call from the client. */
export async function validateLicenseKey(key: string): Promise<ValidationResult> {
  if (!isSaleConfigured()) return { ok: false, reason: 'unconfigured' };
  const body: Record<string, string> = {
    key: key.trim(),
    organization_id: config.polarOrganizationId,
  };
  if (config.polarBenefitId) body.benefit_id = config.polarBenefitId;

  let response: Response;
  try {
    response = await fetch(POLAR_VALIDATE_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Polar-Version': '2026-10' },
      body: JSON.stringify(body),
    });
  } catch {
    return { ok: false, reason: 'network' };
  }

  if (response.status === 404 || response.status === 403 || response.status === 400) {
    let detail: string | undefined;
    try {
      const json = (await response.json()) as { detail?: unknown };
      if (typeof json.detail === 'string') detail = json.detail;
    } catch {
      // No usable body.
    }
    return { ok: false, reason: 'invalid', detail };
  }
  if (!response.ok) return { ok: false, reason: 'network', detail: `HTTP ${response.status}` };

  try {
    const json = (await response.json()) as { status?: string; expires_at?: string | null };
    if (json.status && json.status !== 'granted') return { ok: false, reason: 'invalid', detail: json.status };
    return { ok: true, expiresAt: json.expires_at ?? null };
  } catch {
    return { ok: false, reason: 'network', detail: 'unreadable response' };
  }
}

/** Validate and, on success, remember the key on this device. */
export async function activateLicenseKey(key: string): Promise<ValidationResult> {
  const result = await validateLicenseKey(key);
  if (result.ok) {
    store.set({ licenseKey: key.trim(), expiresAt: result.expiresAt, validatedAt: new Date().toISOString() });
  }
  return result;
}

export function removeLicenseKey(): void {
  store.reset();
}

/** Re-check a saved key when it is due; called once when the app starts. */
async function recheckIfDue(): Promise<void> {
  const state = store.get();
  if (!state.licenseKey || !state.validatedAt) return;
  const due = Date.now() - Date.parse(state.validatedAt) > RECHECK_HOURS * 3600 * 1000;
  if (!due) return;
  const result = await validateLicenseKey(state.licenseKey);
  if (result.ok) {
    store.set({ ...state, expiresAt: result.expiresAt, validatedAt: new Date().toISOString() });
  } else if (result.reason === 'invalid') {
    store.reset();
  }
  // A network failure changes nothing: the grace period decides.
}

/** Where the store-purchase check will go for the Android and iOS builds. */
function storeEntitlement(): boolean {
  return false;
}

export type Entitlement = { pro: boolean; state: ProState; loaded: boolean };

export function useEntitlement(): Entitlement {
  useEffect(() => {
    void store.load().then(recheckIfDue);
  }, []);
  const state = useSyncExternalStore(store.subscribe, store.get, store.get);
  const loaded = useSyncExternalStore(store.subscribe, store.isLoaded, store.isLoaded);
  return { pro: isPro(state) || storeEntitlement(), state, loaded };
}
