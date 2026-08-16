import { CardStatic } from "./ui/card";
import { cn } from "@/lib/utils";

export function DrugCard({
  name,
  drugClass,
  pillLabel,
  pillValue,
  chip,
  tone = "teal",
  footnote,
  warning,
}: {
  name: string;
  drugClass: string;
  pillLabel: string;
  pillValue: string;
  chip?: string;
  tone?: "teal" | "violet";
  footnote?: string;
  warning?: string;
}) {
  return (
    <CardStatic className="flex h-full flex-col">
      <div className="font-display text-[17px] font-bold text-ink">{name}</div>
      <div className="mb-3 text-[11px] text-slate-500">{drugClass}</div>

      <div
        className={cn(
          "mb-2.5 rounded-lg p-2.5 text-center text-white",
          tone === "teal"
            ? "bg-gradient-to-br from-teal to-ink"
            : "bg-gradient-to-br from-violet to-ink"
        )}
      >
        <div className="text-[10px] opacity-85">{pillLabel}</div>
        <div className="font-mono text-[23px] font-extrabold">{pillValue}</div>
      </div>

      {chip && (
        <span
          className={cn(
            "mb-2.5 inline-block w-fit rounded-md px-2.5 py-1 text-xs font-semibold",
            tone === "teal" ? "bg-cyan-50 text-teal" : "bg-violet-soft text-violet-deep"
          )}
        >
          {chip}
        </span>
      )}

      {footnote && <div className="mb-2 text-xs text-slate-600">{footnote}</div>}
      {warning && <div className="mt-auto text-[11px] text-danger">⚠️ {warning}</div>}
    </CardStatic>
  );
}
