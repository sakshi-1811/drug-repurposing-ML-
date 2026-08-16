import * as React from "react";
import { useNavigate } from "react-router-dom";
import { ClipboardList, Pill, Dna, FlaskConical, SearchIcon } from "lucide-react";
import { Header } from "@/components/Header";
import { Disclaimer } from "@/components/Disclaimer";
import { KpiRow } from "@/components/KpiRow";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Slider } from "@/components/ui/slider";
import { api, type DiseaseList, type HomeSummary } from "@/lib/api";

export function HomePage() {
  const navigate = useNavigate();
  const [diseases, setDiseases] = React.useState<DiseaseList | null>(null);
  const [summary, setSummary] = React.useState<HomeSummary | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  const [diseaseName, setDiseaseName] = React.useState("");
  const [freeText, setFreeText] = React.useState("");
  const [age, setAge] = React.useState(30);
  const [gender, setGender] = React.useState("Male");
  const [severity, setSeverity] = React.useState(3);

  React.useEffect(() => {
    Promise.all([api.diseases(), api.homeSummary()])
      .then(([d, s]) => {
        setDiseases(d);
        setSummary(s);
        if (d.all.length) setDiseaseName(d.all[0]);
      })
      .catch((e) => setError(e.message));
  }, []);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const chosen = freeText.trim() || diseaseName;
    if (!chosen) return;
    const params = new URLSearchParams({
      disease: chosen,
      age: String(age),
      gender,
      severity: String(severity),
    });
    navigate(`/results?${params.toString()}`);
  }

  return (
    <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
      <Header subtitle="Match newly-presenting or hard-to-treat conditions against established, already-approved medicines." />
      <Disclaimer />

      {error && (
        <div className="my-4 rounded-lg border border-danger/30 bg-red-50 px-4 py-3 text-sm text-danger">
          Couldn't reach the API — is the backend running? ({error})
        </div>
      )}

      {summary && (
        <>
          <KpiRow
            items={[
              { icon: <ClipboardList className="mx-auto text-teal" />, label: "Curated Conditions", value: String(summary.curated_conditions) },
              { icon: <Pill className="mx-auto text-teal" />, label: "Reference Medicines", value: String(summary.reference_drugs) },
              { icon: <Dna className="mx-auto text-teal" />, label: "ML Training Records", value: summary.ml_training_records.toLocaleString() },
              { icon: <FlaskConical className="mx-auto text-teal" />, label: "Candidate Compounds", value: String(summary.candidate_compounds) },
            ]}
          />
          <div className="h-6" />
        </>
      )}

      <Card>
        <div className="mb-4 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
          <SearchIcon className="h-4.5 w-4.5 text-teal" />
          Patient Case Entry
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="sm:col-span-2">
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">Select a condition</label>
              <Select value={diseaseName} onChange={(e) => setDiseaseName(e.target.value)}>
                {(diseases?.all ?? []).map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </Select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">…or type to search</label>
              <Input
                placeholder="e.g. migraine"
                value={freeText}
                onChange={(e) => setFreeText(e.target.value)}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">Patient age (years)</label>
              <Input
                type="number"
                min={0}
                max={120}
                value={age}
                onChange={(e) => setAge(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">Gender</label>
              <Select value={gender} onChange={(e) => setGender(e.target.value)}>
                <option>Male</option>
                <option>Female</option>
                <option>Other</option>
              </Select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Severity level ({severity}/5)
              </label>
              <div className="flex h-10 items-center">
                <Slider
                  min={1}
                  max={5}
                  step={1}
                  value={severity}
                  onChange={(e) => setSeverity(Number(e.target.value))}
                />
              </div>
            </div>
          </div>

          <Button type="submit" size="lg">
            <SearchIcon className="h-4 w-4" />
            Get Recommendation
          </Button>
        </form>
      </Card>

      <div className="my-7 border-t border-border" />
      <p className="text-sm text-slate-500">
        Use the nav bar above to jump to <b>Recommendation Results</b>, the <b>Dashboard</b>, or{" "}
        <b>Doctor Chat</b>. Doctors can also upload a patient dataset from the Dashboard page.
      </p>
    </div>
  );
}
