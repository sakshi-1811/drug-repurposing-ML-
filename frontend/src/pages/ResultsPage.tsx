import * as React from "react";
import { useSearchParams, useNavigate, Link } from "react-router-dom";
import { Pill, Brain, ArrowLeft } from "lucide-react";
import { Header } from "@/components/Header";
import { Disclaimer } from "@/components/Disclaimer";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Select } from "@/components/ui/select";
import { DrugCard } from "@/components/DrugCard";
import { EcgDivider } from "@/components/EcgDivider";
import { api, type RecommendResponse } from "@/lib/api";

export function ResultsPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const disease = params.get("disease") ?? "";
  const age = params.get("age") ?? "";
  const gender = params.get("gender") ?? "";
  const severity = Number(params.get("severity") ?? 3);

  const [data, setData] = React.useState<RecommendResponse | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);
  const [category, setCategory] = React.useState<string | null>(null);

  const load = React.useCallback(
    (categoryOverride?: string) => {
      if (!disease) return;
      setLoading(true);
      api
        .recommend({
          disease_name: disease,
          age: Number(age) || 30,
          gender: gender || "Male",
          severity,
          category_override: categoryOverride ?? null,
        })
        .then((res) => {
          setData(res);
          setCategory(res.chosen_category);
          setError(null);
        })
        .catch((e) => setError(e.message))
        .finally(() => setLoading(false));
    },
    [disease, age, gender, severity]
  );

  React.useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [disease, age, gender, severity]);

  if (!disease) {
    return (
      <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
        <Header subtitle="Curated clinical reference, cross-checked against a trained ML repurposing model." />
        <Card className="mt-4">
          <p className="text-sm text-slate-600">No search yet. Go to Search and look up a condition first.</p>
          <Button className="mt-4" onClick={() => navigate("/")}>
            <ArrowLeft className="h-4 w-4" /> Back to Home
          </Button>
        </Card>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
      <Header subtitle="Curated clinical reference, cross-checked against a trained ML repurposing model." />
      <Disclaimer />

      <Card className="my-4 flex flex-wrap gap-6">
        <div><b>Condition:</b> {disease}</div>
        <div><b>Age:</b> {age} yrs</div>
        <div><b>Gender:</b> {gender}</div>
        <div><b>Severity:</b> {severity}/5</div>
      </Card>

      {error && (
        <div className="my-4 rounded-lg border border-danger/30 bg-red-50 px-4 py-3 text-sm text-danger">
          {error}
        </div>
      )}

      {loading && <p className="text-sm text-slate-500">Loading recommendations…</p>}

      {data && (
        <>
          {/* ---------------- Curated section ---------------- */}
          <section>
            <div className="mb-1 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
              <Pill className="h-4.5 w-4.5 text-teal" />
              Drug Repurposing
            </div>
            <p className="mb-3 text-[12.5px] text-slate-500">
              Established medicines matched against this condition, scored by a transparent, rule-based
              repurposing match — not a black-box prediction.
            </p>

            {data.curated_source === "curated" && (
              <>
                <Badge tone="curated" className="mb-4">
                  Curated clinical reference
                </Badge>
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                  {data.curated_drugs.map((d) => (
                    <DrugCard
                      key={d.name}
                      name={d.name}
                      drugClass={d.drug_class}
                      pillLabel="Clinical Match Score"
                      pillValue={`${d.match_score}%`}
                      chip={d.line}
                      footnote={d.typical_role}
                      warning={d.common_side_effects}
                    />
                  ))}
                </div>
              </>
            )}

            {data.curated_source === "dataset" && (
              <>
                <Badge tone="dataset" className="mb-4">
                  Dataset reference (unverified)
                </Badge>
                <div className="rounded-xl border border-teal-light/40 bg-cyan-50 px-4 py-3.5 text-[13px] text-teal-deep">
                  No curated clinical entry exists for <b>{disease}</b> yet. The uploaded dataset lists these
                  treatments on record: <b>{data.dataset_fallback_text}</b>. Verify against current clinical
                  guidelines before use.
                </div>
              </>
            )}

            {data.curated_source === "none" && (
              <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
                No reference treatment data found for <b>{disease}</b>. Add it to the curated knowledge base, or
                consult a clinician.
              </div>
            )}
          </section>

          <div className="my-8">
            <EcgDivider />
          </div>

          {/* ---------------- ML section ---------------- */}
          <section>
            <div className="mb-1 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
              <Brain className="h-4.5 w-4.5 text-violet" />
              Data-Driven Repurposing Match — Trained ML Model
            </div>
            <p className="mb-3 text-[12.5px] text-slate-500">
              A separate signal: a classifier trained on 20,000 drug–disease records, ranking all catalogued
              compounds by predicted repurposing fit for this disease category.
            </p>

            <div className="mb-4 max-w-xs">
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Closest disease category (auto-guessed, editable)
              </label>
              <Select
                value={category ?? data.chosen_category}
                onChange={(e) => {
                  setCategory(e.target.value);
                  load(e.target.value);
                }}
              >
                {data.all_categories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </Select>
            </div>

            <Badge tone="ml" className="mb-4">
              Model prediction
            </Badge>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              {data.ml_drugs.map((d) => (
                <DrugCard
                  key={d.drug_name}
                  name={d.drug_name}
                  drugClass={d.drug_class}
                  pillLabel="Predicted Match"
                  pillValue={`${(d.match_probability * 100).toFixed(1)}%`}
                  chip={d.clinical_trial_phase}
                  tone="violet"
                  footnote={`Dosage form on record: ${d.dosage_form}`}
                />
              ))}
            </div>

            <div className="mt-5 rounded-xl border border-violet-soft border-l-4 border-l-violet bg-violet-soft/60 px-4 py-3.5 text-[12.5px] leading-relaxed text-violet-deep">
              🧠 <b>How to read this score:</b> this classifier combines a compound's clinical trial maturity
              with two engineered pharmacology features — target/gene overlap with genes relevant to this
              disease category, and a drug-class–to–category compatibility score. Together these let the model
              surface genuinely different, clinically sensible candidates per category. See the Dashboard's
              Model Performance section for accuracy, ROC-AUC, and the full feature-importance breakdown.
            </div>
          </section>

          <div className="my-8 border-t border-border" />
          <Link to="/">
            <Button variant="outline">
              <ArrowLeft className="h-4 w-4" /> New Search
            </Button>
          </Link>
        </>
      )}
    </div>
  );
}
