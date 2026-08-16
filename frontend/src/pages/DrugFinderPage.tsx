import * as React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Pill, Download, SearchIcon } from "lucide-react";
import { Header } from "@/components/Header";
import { Disclaimer } from "@/components/Disclaimer";
import { Card, CardStatic } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { KpiRow } from "@/components/KpiRow";
import { DiseaseAccordion } from "@/components/DiseaseAccordion";
import { api, type DrugFinderResponse } from "@/lib/api";

// Same teal/violet/amber palette already used across the app's theme tokens
// (tailwind.config.js), reused here for the category pie chart's slices.
const PIE_COLORS = ["#0e7490", "#6d28d9", "#d97706", "#67e8f9", "#4c1d95", "#dc2626", "#155e75"];

function downloadCsv(data: DrugFinderResponse) {
  const headers = [
    "Disease Name", "Disease Category", "Symptoms", "Confidence Score",
    "Clinical Trial Phase", "Drug Similarity Score", "Side Effects",
    "Target Proteins", "Gene Targets",
  ];
  const rows = data.diseases.map((d) => [
    d.disease_name, d.disease_category, d.symptoms,
    d.confidence_score != null ? d.confidence_score.toFixed(4) : "N/A",
    d.clinical_trial_phase,
    d.drug_similarity_score != null ? d.drug_similarity_score.toFixed(4) : "N/A",
    d.side_effects, d.target_proteins, d.gene_targets,
  ]);
  const escape = (v: string) => `"${v.replace(/"/g, '""')}"`;
  const csv = [headers, ...rows].map((r) => r.map((c) => escape(String(c))).join(",")).join("\n");

  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${data.drug_name.replace(/\s+/g, "_")}_diseases.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export function DrugFinderPage() {
  const [allDrugs, setAllDrugs] = React.useState<string[]>([]);
  const [query, setQuery] = React.useState("");
  const [selectedDrug, setSelectedDrug] = React.useState<string | null>(null);
  const [data, setData] = React.useState<DrugFinderResponse | null>(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    api.drugs().then((res) => setAllDrugs(res.drugs)).catch((e) => setError(e.message));
  }, []);

  function runSearch(drugName: string) {
    const trimmed = drugName.trim();
    if (!trimmed) return;
    setLoading(true);
    setError(null);
    setSelectedDrug(trimmed);
    api
      .drugDiseases(trimmed)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    runSearch(query);
  }

  const diseases = data?.diseases ?? [];
  const hasEnoughForCharts = diseases.length >= 2;

  const barData = diseases
    .filter((d) => d.confidence_score != null)
    .map((d) => ({
      name: d.disease_name.length > 14 ? `${d.disease_name.slice(0, 14)}…` : d.disease_name,
      confidence: Math.round((d.confidence_score as number) * 1000) / 10, // percent, 1 decimal
    }));

  const categoryCounts = diseases.reduce<Record<string, number>>((acc, d) => {
    const key = d.disease_category || "N/A";
    acc[key] = (acc[key] ?? 0) + 1;
    return acc;
  }, {});
  const pieData = Object.entries(categoryCounts).map(([name, value]) => ({ name, value }));

  return (
    <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
      <Header subtitle="Start from a medicine and see every condition it's linked to in the reference dataset." />
      <Disclaimer />

      <Card>
        <div className="mb-4 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
          <Pill className="h-4.5 w-4.5 text-teal" />
          Drug → Disease Finder
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1">
            <label className="mb-1.5 block text-xs font-semibold text-slate-600">
              Search a drug (type to filter, or pick from the list)
            </label>
            <Input
              list="drug-finder-options"
              placeholder="e.g. Metformin"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <datalist id="drug-finder-options">
              {allDrugs.map((d) => (
                <option key={d} value={d} />
              ))}
            </datalist>
          </div>
          <Button type="submit" size="lg" disabled={!query.trim()}>
            <SearchIcon className="h-4 w-4" />
            Search
          </Button>
        </form>
        <p className="mt-2 text-[11.5px] text-slate-400">{allDrugs.length.toLocaleString()} drugs available in the dataset.</p>
      </Card>

      {error && (
        <div className="my-4 rounded-lg border border-danger/30 bg-red-50 px-4 py-3 text-sm text-danger">
          {error}
        </div>
      )}

      {loading && <p className="mt-4 text-sm text-slate-500">Looking up diseases…</p>}

      {!loading && data && diseases.length === 0 && (
        <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          No diseases found for the selected drug.
        </div>
      )}

      {!loading && data && diseases.length > 0 && (
        <>
          {/* ---------------- Summary card ---------------- */}
          <div className="mt-6">
            <KpiRow
              items={[
                { icon: <Pill className="mx-auto text-teal" />, label: "Drug Name", value: data.drug_name },
                { icon: "🦠", label: "Diseases Found", value: String(data.diseases_found) },
                {
                  icon: "🎯",
                  label: "Avg. Confidence Score",
                  value: data.avg_confidence_score != null ? `${(data.avg_confidence_score * 100).toFixed(1)}%` : "N/A",
                },
                {
                  icon: "🧬",
                  label: "Avg. Drug Similarity",
                  value: data.avg_drug_similarity != null ? data.avg_drug_similarity.toFixed(2) : "N/A",
                },
              ]}
            />
          </div>

          {/* ---------------- Charts ---------------- */}
          {hasEnoughForCharts && (
            <div className="mt-6 grid grid-cols-1 gap-6 md:grid-cols-2">
              <CardStatic>
                <div className="mb-2 text-sm font-semibold text-ink">Confidence Score by Disease</div>
                <ResponsiveContainer width="100%" height={240}>
                  <BarChart data={barData} margin={{ top: 4, right: 8, left: -20, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                    <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-25} textAnchor="end" height={55} />
                    <YAxis tick={{ fontSize: 11 }} unit="%" />
                    <Tooltip
                      contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
                      cursor={{ fill: "rgba(14,116,144,0.06)" }}
                      formatter={(v: number) => [`${v}%`, "Confidence"]}
                    />
                    <Bar dataKey="confidence" fill="#0e7490" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </CardStatic>

              <CardStatic>
                <div className="mb-2 text-sm font-semibold text-ink">Disease Categories</div>
                <ResponsiveContainer width="100%" height={240}>
                  <PieChart>
                    <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={85} label={{ fontSize: 11 }}>
                      {pieData.map((_, i) => (
                        <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }} />
                  </PieChart>
                </ResponsiveContainer>
              </CardStatic>
            </div>
          )}

          {/* ---------------- Download + disease list ---------------- */}
          <div className="mt-8 mb-3 flex flex-wrap items-center justify-between gap-3">
            <div className="font-display text-lg font-extrabold text-ink">
              Diseases treated by {data.drug_name}
            </div>
            <Button variant="outline" onClick={() => downloadCsv(data)}>
              <Download className="h-4 w-4" /> Download CSV
            </Button>
          </div>

          <div className="flex flex-col gap-3">
            {diseases.map((d) => (
              <DiseaseAccordion key={d.disease_name} disease={d} />
            ))}
          </div>
        </>
      )}

      {!data && !loading && !error && (
        <p className="mt-6 text-sm text-slate-500">
          Pick a drug above and hit Search — every {selectedDrug ? "other " : ""}condition it treats in the
          reference dataset will show up here, complete with symptoms, confidence, and side effects.
        </p>
      )}
    </div>
  );
}
