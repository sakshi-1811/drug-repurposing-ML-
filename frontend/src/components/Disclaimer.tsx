import { AlertTriangle } from "lucide-react";

export function Disclaimer() {
  return (
    <div className="my-4 flex gap-3 rounded-xl border border-amber-200 border-l-4 border-l-amber bg-amber-50 px-4 py-3.5 text-[12.5px] leading-relaxed text-amber-900">
      <AlertTriangle className="mt-0.5 h-4 w-4 flex-shrink-0 text-amber" />
      <p>
        <b>Educational decision-support demo only — not a substitute for professional medical advice.</b>{" "}
        Recommendations are drawn from a curated reference of commonly accepted, well-documented first-line
        treatments. They are not a substitute for a licensed clinician's judgment, official clinical guidelines,
        drug labeling, or individualized patient assessment. No AI system can self-certify "clinical proof" —
        always verify with a physician/pharmacist and current prescribing information before treating a patient.
      </p>
    </div>
  );
}
