import * as React from "react";
import { cn } from "@/lib/utils";

type Tone = "curated" | "dataset" | "ml" | "neutral";

const toneClasses: Record<Tone, string> = {
  curated: "bg-emerald-100 text-emerald-800",
  dataset: "bg-amber-soft text-amber-800",
  ml: "bg-violet-soft text-violet-deep",
  neutral: "bg-slate-100 text-slate-700",
};

export function Badge({
  tone = "neutral",
  className,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & { tone?: Tone }) {
  return (
    <span
      className={cn(
        "inline-block rounded-full px-3 py-1 text-[11px] font-bold uppercase tracking-wide",
        toneClasses[tone],
        className
      )}
      {...props}
    />
  );
}
