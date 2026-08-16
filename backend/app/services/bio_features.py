"""
Domain knowledge used to give the dataset (and therefore the model) genuine
drug<->disease structure, instead of the original random label.

Where this comes from
----------------------
`drug_repurposing_dataset.csv` already stores real, drug-appropriate
pharmacology per drug (target_proteins, gene_targets, drug_class — e.g.
Hydroxychloroquine/Antimalarial targeting TLR7/TLR9, Adalimumab/TNF-alpha
Inhibitor targeting TNF). That part was done properly. The only thing
missing was ever *using* it: `repurposed_label` was assigned independently
of all of it (see CHANGES.md for the diagnosis). This module supplies the
two pieces of domain knowledge needed to connect them:

1. DISEASE_GENE_PANELS — which target proteins/genes are biologically
   relevant to each of the 12 disease categories, using the dataset's own
   vocabulary (e.g. Oncology cares about EGFR/HER2/BRAF/TP53...; Autoimmune
   cares about TNF/IL6R/NF-kB...).
2. CLASS_CATEGORY_COMPAT — a coarse, domain-informed plausibility score for
   "would a drug of this class ever realistically be used/repurposed for
   this disease category", including real repurposing stories already
   present in the drug roster (Hydroxychloroquine: antimalarial -> lupus/RA;
   Methotrexate: antifolate/oncology -> rheumatoid arthritis/psoriasis;
   Thalidomide: sedative -> multiple myeloma).

Neither is claimed to be clinically authoritative — it's a defensible,
documented simplification appropriate for a course project, and it's kept
in one auditable place rather than buried in a label-generation script.
"""

DISEASE_GENE_PANELS = {
    "Autoimmune": {"TNF", "IL6R", "NF-kB", "NFKB1", "NLRP3", "TLR7", "TLR9",
                   "GCR", "NR3C1", "CD20", "MS4A1", "DHFR"},
    "Cardiovascular": {"ACE", "ACE2", "AT1R", "AGTR1", "HMG-CoA", "HMGCR",
                       "P2Y12", "P2RY12", "L-VGCC", "CACNA1C", "NKCC2",
                       "SLC12A1", "MR", "NR3C2", "VKORC1", "COX1", "PTGS1"},
    "Dermatological": {"TNF", "GCR", "NR3C1", "IL6R", "EGFR", "DHFR"},
    "Endocrine": {"ESR1", "ESR2", "AR", "GCR", "NR3C1", "AMPK", "PRKAA1",
                  "MR", "NR3C2"},
    "Hematological": {"VKORC1", "P2Y12", "P2RY12", "XO", "XDH", "CD20",
                      "MS4A1", "BCL2", "TOP2A", "TOP2B"},
    "Infectious": {"PBP", "PBP1", "PBP2", "23S rRNA", "50S ribosome",
                   "D-Ala-D-Ala", "ACE2", "TLR7", "TLR9", "DNA"},
    "Metabolic": {"XO", "XDH", "AMPK", "PRKAA1", "HMG-CoA", "HMGCR",
                  "H+K+ATPase", "ATP4A", "INPP1"},
    "Musculoskeletal": {"COX1", "COX2", "PTGS1", "PTGS2", "TNF", "ESR1",
                        "ESR2", "GCR", "NR3C1"},
    "Neurological": {"AChE", "ACHE", "BChE", "BCHE", "D2R", "D3R", "D4R",
                     "DRD2", "DRD3", "DRD4", "L-VGCC", "CACNA1C", "DAT",
                     "SLC6A3", "DDC", "AADC", "GSK3B", "5-HT2A", "HTR2A",
                     "SERT", "SLC6A4"},
    "Oncology": {"EGFR", "HER2", "ERBB2", "ERBB3", "VEGFR", "KDR", "PDGFR",
                 "PDGFRA", "BRAF", "BCR-ABL", "ABL1", "KIT", "CD20", "MS4A1",
                 "PD-1", "PD-L1", "PDCD1", "CD274", "BCL2", "TOP2A", "TOP2B",
                 "TS", "TYMS", "Tubulin", "TUBA1A", "mTOR", "MTOR", "PSMB5",
                 "PSMB6", "CRBN", "IKZF1", "TP53", "DNA", "DHFR"},
    "Psychiatric": {"D2R", "D3R", "D4R", "DRD2", "DRD3", "DRD4", "SERT",
                    "SLC6A4", "5-HT2A", "HTR2A", "GSK3B", "INPP1", "DAT",
                    "SLC6A3"},
    "Respiratory": {"TNF", "GCR", "NR3C1", "IL6R", "PDE5", "PDE5A"},
}

_DEFAULT_COMPAT = 0.15

CLASS_CATEGORY_COMPAT = {
    "ACE Inhibitor":              {"Cardiovascular": 0.90, "Endocrine": 0.30},
    "AChEI":                      {"Neurological": 0.90},
    "ARB":                        {"Cardiovascular": 0.90, "Endocrine": 0.30},
    "Aldosterone Antagonist":     {"Cardiovascular": 0.85, "Endocrine": 0.30},
    "Alkylating Agent":           {"Oncology": 0.95, "Autoimmune": 0.30},
    "Anthracycline":              {"Oncology": 0.95},
    "Anti-gout":                  {"Metabolic": 0.90},
    "Anticoagulant":              {"Cardiovascular": 0.90, "Hematological": 0.60},
    "Antifolate":                 {"Oncology": 0.85, "Autoimmune": 0.70, "Dermatological": 0.60},
    "Antimalarial":               {"Infectious": 0.90, "Autoimmune": 0.80, "Dermatological": 0.40},
    "Antiplatelet":               {"Cardiovascular": 0.90, "Hematological": 0.40},
    "Antipsychotic":              {"Psychiatric": 0.95},
    "Atypical Antipsychotic":     {"Psychiatric": 0.95},
    "Beta-lactam":                {"Infectious": 0.95},
    "Biguanide":                  {"Metabolic": 0.95, "Endocrine": 0.40},
    "CCB":                        {"Cardiovascular": 0.90, "Neurological": 0.30},
    "Corticosteroid":             {"Autoimmune": 0.85, "Respiratory": 0.80,
                                    "Dermatological": 0.75, "Musculoskeletal": 0.60},
    "Dopamine Precursor":         {"Neurological": 0.95},
    "EGFR Inhibitor":             {"Oncology": 0.95},
    "Glycopeptide":               {"Infectious": 0.95},
    "IL-6R Inhibitor":            {"Autoimmune": 0.90, "Respiratory": 0.30},
    "Immunomodulator":            {"Autoimmune": 0.80, "Oncology": 0.80, "Dermatological": 0.40},
    "Loop Diuretic":              {"Cardiovascular": 0.85, "Endocrine": 0.20},
    "Macrolide":                  {"Infectious": 0.90, "Respiratory": 0.30},
    "Monoclonal Antibody":        {"Oncology": 0.85, "Autoimmune": 0.60},
    "Mood Stabilizer":            {"Psychiatric": 0.95, "Neurological": 0.30},
    "Multikinase Inhibitor":      {"Oncology": 0.90},
    "NSAID":                      {"Musculoskeletal": 0.90, "Autoimmune": 0.40},
    "PD-1 Inhibitor":             {"Oncology": 0.95},
    "PDE5i":                      {"Cardiovascular": 0.50, "Respiratory": 0.40, "Endocrine": 0.30},
    "PPI":                        {"Metabolic": 0.70},
    "Proteasome Inhibitor":       {"Oncology": 0.95},
    "SERM":                       {"Oncology": 0.80, "Musculoskeletal": 0.50, "Endocrine": 0.30},
    "SSRI":                       {"Psychiatric": 0.95, "Neurological": 0.20},
    "Statin":                     {"Cardiovascular": 0.90, "Metabolic": 0.40},
    "TKI":                        {"Oncology": 0.95},
    "TNF-alpha Inhibitor":        {"Autoimmune": 0.90, "Dermatological": 0.60, "Respiratory": 0.20},
    "Xanthine Oxidase Inhibitor": {"Metabolic": 0.90, "Hematological": 0.20},
}

ALL_CATEGORIES = sorted(DISEASE_GENE_PANELS.keys())


def _split(field: str) -> set:
    if not isinstance(field, str) or not field.strip():
        return set()
    return {t.strip() for t in field.split(";") if t.strip()}


def gene_overlap_count(target_proteins: str, gene_targets: str, category: str) -> int:
    """How many of a drug's known target proteins/genes fall in this disease
    category's biologically-relevant panel."""
    panel = DISEASE_GENE_PANELS.get(category, set())
    drug_symbols = _split(target_proteins) | _split(gene_targets)
    return len(drug_symbols & panel)


def class_compat_score(drug_class: str, category: str) -> float:
    """Coarse plausibility (0-1) that this drug class would be used/repurposed
    for this disease category."""
    return CLASS_CATEGORY_COMPAT.get(drug_class, {}).get(category, _DEFAULT_COMPAT)
