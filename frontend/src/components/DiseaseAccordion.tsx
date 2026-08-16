import type { DrugDiseaseEntry } from "@/lib/api";

// Splits a semicolon-separated dataset field ("nausea;fatigue;rash") into
// small pill chips. Falls back to a plain "N/A" chip for missing data.
function ChipList({ text, tone }: { text: string; tone: "slate" | "danger" }) {
  if (!text || text === "N/A") {
    return <span className="text-xs text-slate-400">N/A</span>;
  }
  const items = text.split(";").map((s) => s.trim()).filter(Boolean);
  return (
    <div className="flex flex-wrap gap-1.5">
      {items.map((item, i) => (
        <span
          key={i}
          className={
            tone === "danger"
              ? "rounded-md bg-red-50 px-2 py-0.5 text-[11px] font-medium text-danger"
              : "rounded-md bg-surface px-2 py-0.5 text-[11px] font-medium text-slate-600"
          }
        >
          {item}
        </span>
      ))}
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="mb-1 text-[10.5px] font-bold uppercase tracking-wide text-slate-500">{label}</div>
      {children}
    </div>
  );
}

// Professional, collapsible per-disease card (the "expander"). Built on the
// native <details>/<summary> element so no new accordion dependency is
// needed — same visual language (rounded-2xl / border / shadow-card) as the
// rest of the app's CardStatic component.
export function DiseaseAccordion({ disease }: { disease: DrugDiseaseEntry }) {
  const confidencePct =
    disease.confidence_score != null ? `${(disease.confidence_score * 100).toFixed(1)}%` : "N/A";
  const similarity = disease.drug_similarity_score != null ? disease.drug_similarity_score.toFixed(2) : "N/A";

  return (
    <details className="group rounded-2xl border border-border bg-white shadow-card open:shadow-card-hover">
      <summary className="flex cursor-pointer list-none items-center justify-between gap-3 px-5 py-4">
        <div className="flex items-center gap-3">
          <span className="font-display text-[15px] font-bold text-ink">{disease.disease_name}</span>
          <span className="rounded-full bg-cyan-50 px-2.5 py-0.5 text-[11px] font-semibold text-teal">
            {disease.disease_category}
          </span>
        </div>
        <div className="flex items-center gap-3">
          <span className="rounded-lg bg-gradient-to-br from-teal to-ink px-2.5 py-1 font-mono text-xs font-extrabold text-white">
            {confidencePct}
          </span>
          <span className="text-slate-400 transition-transform group-open:rotate-180">▾</span>
        </div>
      </summary>

      <div className="grid grid-cols-1 gap-4 border-t border-border px-5 py-4 sm:grid-cols-2">
        <Field label="Symptoms">
          <ChipList text={disease.symptoms} tone="slate" />
        </Field>
        <Field label="Side Effects">
          <ChipList text={disease.side_effects} tone="danger" />
        </Field>
        <Field label="Clinical Trial Phase">
          <span className="text-[13px] text-slate-700">{disease.clinical_trial_phase}</span>
        </Field>
        <Field label="Drug Similarity Score">
          <span className="font-mono text-[13px] text-slate-700">{similarity}</span>
        </Field>
        <Field label="Target Proteins">
          <span className="text-[13px] text-slate-700">{disease.target_proteins}</span>
        </Field>
        <Field label="Gene Targets">
          <span className="text-[13px] text-slate-700">{disease.gene_targets}</span>
        </Field>
      </div>
    </details>
  );
}
