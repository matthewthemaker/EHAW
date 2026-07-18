import React from "react";
import type { BiometricPayload } from "@/types/ehaw";

interface BioDashboardProps {
  biometrics: BiometricPayload;
}

type StressLevel = "normal" | "amber" | "red";

const LEVEL_STYLES: Record<StressLevel, { border: string; text: string; dot: string }> = {
  normal: { border: "border-slate-700", text: "text-emerald-400", dot: "bg-emerald-400" },
  amber: { border: "border-amber-500/60", text: "text-amber-400", dot: "bg-amber-400" },
  red: { border: "border-red-500/70", text: "text-red-400", dot: "bg-red-400" },
};

function heartRateLevel(bpm: number): StressLevel {
  if (bpm >= 110 || bpm <= 45) return "red";
  if (bpm >= 95 || bpm <= 52) return "amber";
  return "normal";
}

function hrvLevel(ms: number): StressLevel {
  if (ms < 20) return "red";
  if (ms < 35) return "amber";
  return "normal";
}

function skinTempLevel(celsius: number): StressLevel {
  if (celsius < 29 || celsius > 36.5) return "red";
  if (celsius < 31 || celsius > 35.5) return "amber";
  return "normal";
}

function gsrLevel(microsiemens: number): StressLevel {
  if (microsiemens >= 10) return "red";
  if (microsiemens >= 6) return "amber";
  return "normal";
}

function HeartIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="h-6 w-6">
      <path d="M12 21s-7.5-4.7-10-9.3C.4 8.1 2.1 4.5 5.6 4.1c2-.2 3.7.9 4.9 2.5 1.2-1.6 2.9-2.7 4.9-2.5 3.5.4 5.2 4 3.6 7.6C19.5 16.3 12 21 12 21z" />
    </svg>
  );
}

function PulseIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="h-6 w-6">
      <path d="M3 12h4l2 8 4-16 2 8h6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function ThermometerIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="h-6 w-6">
      <path
        d="M12 14.5V4a2 2 0 10-4 0v10.5a4 4 0 104 0z"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function DropletIcon(): JSX.Element {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="h-6 w-6">
      <path
        d="M12 2.7s6 6.8 6 11.3a6 6 0 11-12 0c0-4.5 6-11.3 6-11.3z"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

interface MetricCardProps {
  label: string;
  value: string;
  unit: string;
  level: StressLevel;
  icon: JSX.Element;
}

function MetricCard({ label, value, unit, level, icon }: MetricCardProps): JSX.Element {
  const styles = LEVEL_STYLES[level];
  return (
    <div className={`rounded-xl border ${styles.border} bg-slate-900/60 p-4 shadow-sm`}>
      <div className="flex items-center justify-between">
        <div className={`${styles.text}`}>{icon}</div>
        <span className={`h-2.5 w-2.5 rounded-full ${styles.dot}`} aria-hidden="true" />
      </div>
      <p className="mt-3 text-sm text-slate-400">{label}</p>
      <p className="text-2xl font-semibold text-slate-100">
        {value}
        <span className="ml-1 text-sm font-normal text-slate-400">{unit}</span>
      </p>
    </div>
  );
}

export default function BioDashboard({ biometrics }: BioDashboardProps): JSX.Element {
  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
      <MetricCard
        label="Heart Rate"
        value={biometrics.heart_rate.toFixed(0)}
        unit="bpm"
        level={heartRateLevel(biometrics.heart_rate)}
        icon={<HeartIcon />}
      />
      <MetricCard
        label="HRV (RMSSD)"
        value={biometrics.hrv_ms.toFixed(0)}
        unit="ms"
        level={hrvLevel(biometrics.hrv_ms)}
        icon={<PulseIcon />}
      />
      <MetricCard
        label="Skin Temp"
        value={biometrics.skin_temp_c.toFixed(1)}
        unit="°C"
        level={skinTempLevel(biometrics.skin_temp_c)}
        icon={<ThermometerIcon />}
      />
      <MetricCard
        label="GSR"
        value={biometrics.galvanic_skin_response_us.toFixed(1)}
        unit="µS"
        level={gsrLevel(biometrics.galvanic_skin_response_us)}
        icon={<DropletIcon />}
      />
    </div>
  );
}
