import React, { useCallback, useEffect, useRef, useState } from "react";
import BioDashboard from "@/components/BioDashboard";
import AudioTherapy from "@/components/AudioTherapy";
import type { BiometricPayload, EHAWResponse } from "@/types/ehaw";

const API_URL = "http://localhost:8000/api/v1/process-state";
const STREAM_INTERVAL_MS = 3000;

const RESTING_BASELINE: BiometricPayload = {
  heart_rate: 70,
  hrv_ms: 50,
  skin_temp_c: 33.5,
  galvanic_skin_response_us: 2.0,
};

/** Clamp a value into [min, max]. */
function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

/**
 * Emulate one tick of live wearable telemetry: a small random walk around
 * the previous reading, bounded to physiologically plausible ranges.
 */
function driftBiometrics(previous: BiometricPayload): BiometricPayload {
  return {
    heart_rate: clamp(previous.heart_rate + (Math.random() - 0.5) * 12, 45, 160),
    hrv_ms: clamp(previous.hrv_ms + (Math.random() - 0.5) * 8, 5, 120),
    skin_temp_c: clamp(previous.skin_temp_c + (Math.random() - 0.5) * 0.6, 28, 37),
    galvanic_skin_response_us: clamp(
      previous.galvanic_skin_response_us + (Math.random() - 0.5) * 1.5,
      0.2,
      15
    ),
  };
}

export default function Home(): JSX.Element {
  const [liveBiometrics, setLiveBiometrics] = useState<BiometricPayload>(RESTING_BASELINE);
  const [serverState, setServerState] = useState<EHAWResponse | null>(null);
  const [isSyncing, setIsSyncing] = useState<boolean>(false);
  const [syncError, setSyncError] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState<boolean>(true);

  // Keep a ref mirror of the latest biometrics so the interval callback
  // always drifts from the most recent value without needing to be
  // re-created every render.
  const latestBiometricsRef = useRef<BiometricPayload>(RESTING_BASELINE);

  const syncWithServer = useCallback(async (payload: BiometricPayload) => {
    setIsSyncing(true);
    setSyncError(null);
    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) {
        throw new Error(`EHAW backend responded with ${response.status}`);
      }
      const data: EHAWResponse = await response.json();
      setServerState(data);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown sync error";
      setSyncError(
        `Could not reach EHAW backend at ${API_URL} (${message}). ` +
          "Is the FastAPI server running (uvicorn app.main:app --reload)?"
      );
    } finally {
      setIsSyncing(false);
    }
  }, []);

  // Simulated wearable stream: every STREAM_INTERVAL_MS, drift the
  // biometrics and push the new sample to the backend.
  useEffect(() => {
    if (!isStreaming) return;

    const intervalId = setInterval(() => {
      const next = driftBiometrics(latestBiometricsRef.current);
      latestBiometricsRef.current = next;
      setLiveBiometrics(next);
      void syncWithServer(next);
    }, STREAM_INTERVAL_MS);

    return () => clearInterval(intervalId);
  }, [isStreaming, syncWithServer]);

  // Initial sync on mount so the dashboard has data before the first tick.
  useEffect(() => {
    void syncWithServer(RESTING_BASELINE);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-10 sm:px-8">
      <div className="mx-auto max-w-4xl space-y-8">
        <header className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">EHAW</h1>
            <p className="text-sm text-slate-400">
              Emotional Health Assistant for Wellness — live biometric-affective monitor
            </p>
          </div>
          <button
            type="button"
            onClick={() => setIsStreaming((prev) => !prev)}
            className="rounded-lg border border-slate-700 bg-slate-900 px-4 py-2 text-sm font-medium text-slate-200 hover:bg-slate-800"
          >
            {isStreaming ? "Pause stream" : "Resume stream"}
          </button>
        </header>

        {syncError && (
          <div className="rounded-lg border border-red-500/50 bg-red-950/40 px-4 py-3 text-sm text-red-300">
            {syncError}
          </div>
        )}

        <section>
          <h2 className="mb-3 text-sm font-medium uppercase tracking-wide text-slate-400">
            Live Biometrics {isSyncing && <span className="text-slate-500">(syncing…)</span>}
          </h2>
          <BioDashboard biometrics={liveBiometrics} />
        </section>

        {serverState && (
          <>
            <section className="rounded-xl border border-slate-700 bg-slate-900/60 p-6">
              <h2 className="text-sm font-medium uppercase tracking-wide text-slate-400">
                Derived Emotional State
              </h2>
              <div className="mt-3 flex flex-wrap items-baseline gap-x-8 gap-y-2">
                <p className="text-3xl font-bold text-slate-100">
                  {serverState.emotion.primary_label}
                </p>
                <p className="text-sm text-slate-400">
                  V {serverState.emotion.valence.toFixed(2)} · A{" "}
                  {serverState.emotion.arousal.toFixed(2)} · D{" "}
                  {serverState.emotion.dominance.toFixed(2)}
                </p>
              </div>
              <p className="mt-2 text-xs text-slate-500">
                Last updated {new Date(serverState.timestamp).toLocaleTimeString()}
              </p>
            </section>

            <section>
              <AudioTherapy acousticTargets={serverState.acoustic_targets} />
            </section>
          </>
        )}
      </div>
    </main>
  );
}
