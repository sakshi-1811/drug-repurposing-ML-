// Thin fetch wrapper around the DrugRepurpose FastAPI backend. Every type here
// mirrors backend/app/schemas.py 1:1.

export type CuratedDrug = {
  name: string;
  drug_class: string;
  line: string;
  typical_role: string;
  common_side_effects: string;
  match_score: number;
};

export type MlDrug = {
  drug_name: string;
  drug_class: string;
  match_probability: number;
  dosage_form: string;
  clinical_trial_phase: string;
};

export type RecommendResponse = {
  disease_name: string;
  curated_source: "curated" | "dataset" | "none";
  curated_drugs: CuratedDrug[];
  dataset_fallback_text: string | null;
  guessed_category: string | null;
  chosen_category: string;
  all_categories: string[];
  ml_drugs: MlDrug[];
};

export type ChatMessage = { role: "user" | "assistant"; content: string };

export type ChatResponse = { reply: string; source: "rag" | "curated_fallback" };

export type HomeSummary = {
  curated_conditions: number;
  reference_drugs: number;
  ml_training_records: number;
  candidate_compounds: number;
};

export type DiseaseList = { curated: string[]; dataset: string[]; all: string[] };

export type ModelMetrics = {
  available: boolean;
  model_name?: string;
  test_accuracy?: number;
  test_precision?: number;
  test_recall?: number;
  test_roc_auc?: number;
  n_test?: number;
  n_train?: number;
  confusion_matrix?: number[][];
  feature_importance?: { feature: string; importance: number }[];
};

export type DashboardPayload = {
  kpis: {
    curated_conditions: number;
    reference_drugs: number;
    dataset_diseases: number;
    avg_severity: number | null;
  };
  model_metrics: ModelMetrics;
  has_data: boolean;
  top_diseases: { disease: string; count: number }[];
  severity_distribution: { level: string; count: number }[];
  age_group_distribution: { age_group: string; count: number }[];
  dosage_form_distribution: { form: string; count: number }[];
  high_severity_watchlist: { disease: string; count: number }[];
  side_effects_top: { effect: string; count: number }[];
  drug_similarity_top: { drug: string; score: number }[];
  table_sample: Record<string, unknown>[];
  table_total: number;
  columns: string[];
};

export type DrugList = { drugs: string[] };

export type DrugDiseaseEntry = {
  disease_name: string;
  disease_category: string;
  symptoms: string;
  confidence_score: number | null;
  clinical_trial_phase: string;
  drug_similarity_score: number | null;
  side_effects: string;
  target_proteins: string;
  gene_targets: string;
};

export type DrugFinderResponse = {
  drug_name: string;
  diseases_found: number;
  avg_confidence_score: number | null;
  avg_drug_similarity: number | null;
  diseases: DrugDiseaseEntry[];
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  if (!path.startsWith("/api/")) throw new Error("Invalid API path");
  const res = await fetch(path, {
    headers: init?.body && !(init.body instanceof FormData) ? { "Content-Type": "application/json" } : undefined,
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  diseases: () => request<DiseaseList>("/api/diseases"),
  homeSummary: () => request<HomeSummary>("/api/home-summary"),
  recommend: (payload: {
    disease_name: string;
    age: number;
    gender: string;
    severity: number;
    category_override?: string | null;
  }) =>
    request<RecommendResponse>("/api/recommend", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  dashboard: () => request<DashboardPayload>("/api/dashboard"),
  dashboardUpload: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<DashboardPayload>("/api/dashboard/upload", { method: "POST", body: form });
  },
  chat: (message: string, history: ChatMessage[]) =>
    request<ChatResponse>("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message, history }),
    }),
  drugs: () => request<DrugList>("/api/drugs"),
  drugDiseases: (drugName: string) =>
    request<DrugFinderResponse>(`/api/drug-diseases?drug_name=${encodeURIComponent(drugName)}`),
};
