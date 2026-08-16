import * as React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Upload, Gauge } from "lucide-react";
import { Header } from "@/components/Header";
import { Card, CardStatic } from "@/components/ui/card";
import { KpiRow } from "@/components/KpiRow";
import { Button } from "@/components/ui/button";
import { api, type DashboardPayload } from "@/lib/api";

function MiniBarChart({
  data,
  xKey,
  yKey,
  color,
}: {
  data: Record<string, unknown>[];
  xKey: string;
  yKey: string;
  color: string;
}) {
  if (!data.length) return <p className="text-xs text-slate-400">No data.</p>;
  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={data} margin={{ top: 4, right: 8, left: -20, bottom: 4 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
        <XAxis dataKey={xKey} tick={{ fontSize: 11 }} interval={0} angle={-20} textAnchor="end" height={50} />
        <YAxis tick={{ fontSize: 11 }} />
        <Tooltip
          contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e2e8f0" }}
          cursor={{ fill: "rgba(14,116,144,0.06)" }}
        />
        <Bar dataKey={yKey} fill={color} radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function DashboardPage() {
  const [data, setData] = React.useState<DashboardPayload | null>(null);
  const [error, setError] = React.useState<string | null>(null);
  const [uploadedName, setUploadedName] = React.useState<string | null>(null);
  const fileInput = React.useRef<HTMLInputElement>(null);

  const loadDefault = React.useCallback(() => {
    api.dashboard().then(setData).catch((e) => setError(e.message));
  }, []);

  React.useEffect(() => {
    loadDefault();
  }, [loadDefault]);

  function handleUpload(file: File) {
    api
      .dashboardUpload(file)
      .then((res) => {
        setData(res);
        setUploadedName(file.name);
        setError(null);
      })
      .catch((e) => setError(e.message));
  }

  const m = data?.model_metrics;

  return (
    <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
      <Header subtitle="A clinical overview of the dataset, plus real performance metrics for the trained ML model." />

      {error && (
        <div className="my-4 rounded-lg border border-danger/30 bg-red-50 px-4 py-3 text-sm text-danger">
          {error}
        </div>
      )}

      <Card className="my-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="font-display text-sm font-bold text-ink">Doctor Tools</div>
          <p className="text-xs text-slate-500">
            {uploadedName ? `Analyzing uploaded file: ${uploadedName}` : "Analyzing the bundled reference dataset."}
          </p>
        </div>
        <div className="flex gap-2">
          <input
            ref={fileInput}
            type="file"
            accept=".csv"
            className="hidden"
            onChange={(e) => e.target.files?.[0] && handleUpload(e.target.files[0])}
          />
          <Button variant="outline" onClick={() => fileInput.current?.click()}>
            <Upload className="h-4 w-4" /> Upload patient CSV
          </Button>
          {uploadedName && (
            <Button variant="ghost" onClick={() => { setUploadedName(null); loadDefault(); }}>
              Reset to default
            </Button>
          )}
        </div>
      </Card>

      {data && (
        <>
          <KpiRow
            items={[
              { icon: "📋", label: "Curated Conditions", value: String(data.kpis.curated_conditions) },
              { icon: "💊", label: "Reference Drugs", value: String(data.kpis.reference_drugs) },
              { icon: "🦠", label: "Dataset Diseases", value: String(data.kpis.dataset_diseases) },
              { icon: "⚖️", label: "Avg. Severity", value: data.kpis.avg_severity != null ? String(data.kpis.avg_severity) : "—" },
            ]}
          />

          <div className="h-6" />

          <div className="mb-1 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
            <Gauge className="h-4.5 w-4.5 text-violet" />
            Model Performance — Trained ML Classifier
          </div>
          <p className="mb-3 text-[12.5px] text-slate-500">
            Metrics from the held-out test set, produced by train_model.py.
          </p>

          {!m?.available ? (
            <div className="rounded-lg border border-teal-light/40 bg-cyan-50 px-4 py-3 text-sm text-teal-deep">
              Run <code>python train_model.py</code> to (re)generate metrics and see them here.
            </div>
          ) : (
            <>
              <p className="mb-3 text-xs text-slate-500">
                Best model selected via cross-validation: <b>{m.model_name}</b>
              </p>
              <KpiRow
                items={[
                  { icon: "🎯", label: "Test Accuracy", value: `${((m.test_accuracy ?? 0) * 100).toFixed(1)}%` },
                  { icon: "🎚️", label: "Precision", value: `${((m.test_precision ?? 0) * 100).toFixed(1)}%` },
                  { icon: "📶", label: "Recall", value: `${((m.test_recall ?? 0) * 100).toFixed(1)}%` },
                  { icon: "📈", label: "ROC-AUC", value: (m.test_roc_auc ?? 0).toFixed(3) },
                ]}
              />
              <div className="mt-6 grid grid-cols-1 gap-6 md:grid-cols-2">
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">Confusion Matrix (test set)</div>
                  {m.confusion_matrix && (
                    <table className="w-full text-xs">
                      <thead>
                        <tr className="text-slate-500">
                          <th></th>
                          <th className="p-1.5 text-left">Predicted: Not repurposed</th>
                          <th className="p-1.5 text-left">Predicted: Repurposed</th>
                        </tr>
                      </thead>
                      <tbody>
                        {m.confusion_matrix.map((row, i) => (
                          <tr key={i} className="border-t border-border">
                            <td className="p-1.5 font-medium text-slate-500">
                              Actual: {i === 0 ? "Not repurposed" : "Repurposed"}
                            </td>
                            {row.map((v, j) => (
                              <td key={j} className="p-1.5 font-mono">{v}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                  <p className="mt-2 text-[11px] text-slate-500">
                    Evaluated on {m.n_test?.toLocaleString()} held-out records (trained on {m.n_train?.toLocaleString()}).
                  </p>
                </CardStatic>
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">
                    Feature Importance <span className="font-normal text-slate-500">(permutation, ROC-AUC drop)</span>
                  </div>
                  <MiniBarChart
                    data={(m.feature_importance ?? []) as unknown as Record<string, unknown>[]}
                    xKey="feature"
                    yKey="importance"
                    color="#6d28d9"
                  />
                </CardStatic>
              </div>
              {m.feature_importance?.[0] && (
                <div className="mt-5 rounded-xl border border-violet-soft border-l-4 border-l-violet bg-violet-soft/60 px-4 py-3.5 text-[12.5px] leading-relaxed text-violet-deep">
                  🧠 <b>What actually drives this model:</b> <code>{m.feature_importance[0].feature}</code> is
                  still the single strongest signal, but engineered pharmacology features carry real,
                  non-trivial importance too — that's what lets the Recommendation page surface different,
                  clinically sensible drugs per disease category instead of one fixed list.
                </div>
              )}
            </>
          )}

          <div className="my-8 border-t border-border" />

          {!data.has_data ? (
            <p className="text-sm text-slate-500">
              No dataset loaded. Upload a patient CSV above to unlock the analytics below.
            </p>
          ) : (
            <>
              {data.high_severity_watchlist.length > 0 && (
                <>
                  <div className="mb-2 font-display text-base font-bold text-ink">
                    🚨 High-Severity Watchlist (severity ≥ 4)
                  </div>
                  <CardStatic className="mb-8">
                    <MiniBarChart data={data.high_severity_watchlist} xKey="disease" yKey="count" color="#dc2626" />
                  </CardStatic>
                </>
              )}

              <div className="mb-2 font-display text-base font-bold text-ink">📈 Dataset Analytics</div>
              <div className="mb-8 grid grid-cols-1 gap-6 md:grid-cols-2">
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">Top 8 Diseases</div>
                  <MiniBarChart data={data.top_diseases} xKey="disease" yKey="count" color="#0e7490" />
                </CardStatic>
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">Severity Distribution</div>
                  <MiniBarChart data={data.severity_distribution} xKey="level" yKey="count" color="#0e7490" />
                </CardStatic>
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">Age Group Distribution</div>
                  <MiniBarChart data={data.age_group_distribution} xKey="age_group" yKey="count" color="#0e7490" />
                </CardStatic>
                <CardStatic>
                  <div className="mb-2 text-sm font-semibold text-ink">Dosage Form Distribution</div>
                  <MiniBarChart data={data.dosage_form_distribution} xKey="form" yKey="count" color="#0e7490" />
                </CardStatic>
              </div>

              {data.side_effects_top.length > 0 && (
                <>
                  <div className="mb-2 text-sm font-semibold text-ink">
                    Most Frequently Reported Side Effects <span className="font-normal text-slate-500">(deduplicated)</span>
                  </div>
                  <CardStatic className="mb-8">
                    <MiniBarChart data={data.side_effects_top} xKey="effect" yKey="count" color="#dc2626" />
                  </CardStatic>
                </>
              )}

              {data.drug_similarity_top.length > 0 && (
                <>
                  <div className="mb-2 font-display text-base font-bold text-ink">
                    💊 Average Molecular Similarity Score by Drug <span className="font-normal text-slate-500">(exploratory)</span>
                  </div>
                  <CardStatic className="mb-2">
                    <MiniBarChart data={data.drug_similarity_top} xKey="drug" yKey="score" color="#0e7490" />
                  </CardStatic>
                  <p className="mb-8 text-[11px] text-slate-500">
                    This reflects a molecular-similarity feature in the dataset, not a measure of clinical
                    efficacy — it has almost no relationship to repurposing outcomes per the model analysis above.
                  </p>
                </>
              )}

              <div className="mb-2 font-display text-base font-bold text-ink">🔍 Patient Record Explorer</div>
              <CardStatic className="overflow-x-auto">
                <table className="w-full min-w-[700px] text-xs">
                  <thead>
                    <tr className="border-b border-border text-left text-slate-500">
                      {data.columns.slice(0, 8).map((c) => (
                        <th key={c} className="whitespace-nowrap p-2 font-semibold">{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.table_sample.slice(0, 25).map((row, i) => (
                      <tr key={i} className="border-b border-border/60">
                        {data.columns.slice(0, 8).map((c) => (
                          <td key={c} className="whitespace-nowrap p-2 font-mono">{String(row[c] ?? "")}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardStatic>
              <p className="mt-2 text-[11px] text-slate-500">
                Showing {Math.min(25, data.table_sample.length)} of {data.table_total.toLocaleString()} matching records.
              </p>
            </>
          )}
        </>
      )}
    </div>
  );
}
