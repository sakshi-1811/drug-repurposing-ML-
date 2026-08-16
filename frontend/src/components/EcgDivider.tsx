import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * A single heartbeat unit repeated across the viewBox width, used as the
 * app's signature element: a live "vital sign" line that runs beneath the
 * header and between major sections, tying the visual language back to the
 * product's actual subject (matching a condition to a pulse of candidate
 * treatments) rather than a decorative gradient.
 */
function buildWaveform(units: number, unitWidth: number, y: number, amplitude: number): string {
  let d = `M 0 ${y}`;
  for (let i = 0; i < units; i++) {
    const x0 = i * unitWidth;
    d += ` L ${x0 + unitWidth * 0.32} ${y}`;
    d += ` L ${x0 + unitWidth * 0.38} ${y + amplitude * 0.3}`;
    d += ` L ${x0 + unitWidth * 0.44} ${y - amplitude}`;
    d += ` L ${x0 + unitWidth * 0.5} ${y + amplitude * 0.6}`;
    d += ` L ${x0 + unitWidth * 0.56} ${y}`;
    d += ` L ${x0 + unitWidth} ${y}`;
  }
  return d;
}

export function EcgDivider({
  className,
  tone = "teal",
}: {
  className?: string;
  tone?: "teal" | "white";
}) {
  const width = 1200;
  const height = 40;
  const path = buildWaveform(6, width / 6, height / 2, 14);
  const stroke = tone === "white" ? "rgba(255,255,255,0.55)" : "#0e7490";
  const glow = tone === "white" ? "rgba(255,255,255,0.9)" : "#67e8f9";

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      preserveAspectRatio="none"
      className={cn("h-6 w-full", className)}
      aria-hidden="true"
    >
      <path d={path} fill="none" stroke={stroke} strokeWidth={1.5} strokeLinejoin="round" />
      <path
        d={path}
        fill="none"
        stroke={glow}
        strokeWidth={2.5}
        strokeLinejoin="round"
        strokeDasharray="60 940"
        className="animate-pulseTravel"
      />
    </svg>
  );
}
