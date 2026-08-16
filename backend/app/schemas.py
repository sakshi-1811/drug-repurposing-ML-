from pydantic import BaseModel, Field


class RecommendRequest(BaseModel):
    disease_name: str = Field(..., description="Free-text or selected condition name")
    age: int = Field(30, ge=0, le=120)
    gender: str = Field("Male", description="Male | Female | Other")
    severity: int = Field(3, ge=1, le=5)
    category_override: str | None = Field(
        None, description="Override the auto-guessed ML disease category"
    )


class CuratedDrug(BaseModel):
    name: str
    drug_class: str
    line: str
    typical_role: str
    common_side_effects: str
    match_score: int


class MlDrug(BaseModel):
    drug_name: str
    drug_class: str
    match_probability: float
    dosage_form: str
    clinical_trial_phase: str


class RecommendResponse(BaseModel):
    disease_name: str
    curated_source: str  # "curated" | "dataset" | "none"
    curated_drugs: list[CuratedDrug] = []
    dataset_fallback_text: str | None = None
    guessed_category: str | None
    chosen_category: str
    all_categories: list[str]
    ml_drugs: list[MlDrug] = []


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str
    source: str  # "rag" | "curated_fallback"


class DrugDiseaseEntry(BaseModel):
    disease_name: str
    disease_category: str
    symptoms: str
    confidence_score: float | None
    clinical_trial_phase: str
    drug_similarity_score: float | None
    side_effects: str
    target_proteins: str
    gene_targets: str


class DrugFinderResponse(BaseModel):
    drug_name: str
    diseases_found: int
    avg_confidence_score: float | None  # fraction 0-1; frontend formats as %
    avg_drug_similarity: float | None
    diseases: list[DrugDiseaseEntry] = []


class KpiSummary(BaseModel):
    curated_conditions: int
    reference_drugs: int
    dataset_diseases: int
    avg_severity: float | None
    ml_training_records: int
    candidate_compounds: int


class ModelMetrics(BaseModel):
    available: bool
    model_name: str | None = None
    test_accuracy: float | None = None
    test_precision: float | None = None
    test_recall: float | None = None
    test_roc_auc: float | None = None
    n_test: int | None = None
    n_train: int | None = None
    confusion_matrix: list[list[int]] | None = None
    feature_importance: list[dict] | None = None
