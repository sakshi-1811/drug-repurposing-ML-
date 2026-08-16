"""
Curated drug repurposing reference.

This project's core idea: many newly-presenting or hard-to-treat diseases can
be managed by matching them against ESTABLISHED, already-approved medicines
("old medicine, new disease") rather than waiting for a brand-new drug. This
module is the small, hand-curated knowledge base that powers that matching:
each disease maps to the medicines most commonly repurposed/used for it,
based on widely-documented, accepted standards of care.

The "AI configuration" here is a transparent, rule-based match score (see
`repurposing_score` below) — not a black-box model. It is meant as an
educational reference layer, NOT a replacement for official clinical
guidelines (e.g. WHO, NICE, UpToDate) or a prescriber's judgment.

Each disease maps to a list of exactly 3 treatment options (where clinically
reasonable), ordered by typical line of therapy. Fields:
  name              - drug or drug class commonly repurposed/used
  drug_class        - pharmacological class
  line              - "First-line" / "Second-line" / "Adjunct" / etc.
  typical_role      - one-line description of how/why it is used
  common_side_effects - brief, non-exhaustive list
"""

_LINE_BASE_SCORE = {
    "first": 92,
    "second": 80,
    "alternative": 72,
    "adjunct": 66,
    "preventive": 70,
}


def repurposing_score(drug: dict, rank: int = 0) -> int:
    """A transparent, rule-based 'AI match' score (0-100) for how strongly an
    established medicine is being repurposed/matched to this condition.

    This is NOT a trained ML model — it's an explainable scoring rule based on
    line-of-therapy (first-line scores highest) with a small rank-based
    adjustment, so the rationale is fully inspectable rather than a black box.
    """
    line_l = drug.get("line", "").lower()
    base = next((score for key, score in _LINE_BASE_SCORE.items() if key in line_l), 75)
    return max(50, base - rank * 3)


CURATED_TREATMENTS = {
    "common cold": [
        {"name": "Paracetamol (Acetaminophen)", "drug_class": "Analgesic/antipyretic", "line": "First-line",
         "typical_role": "Relieves fever and body aches", "common_side_effects": "Rare at normal dose; liver risk in overdose"},
        {"name": "Pseudoephedrine", "drug_class": "Decongestant", "line": "Adjunct",
         "typical_role": "Reduces nasal congestion", "common_side_effects": "Insomnia, raised heart rate"},
        {"name": "Dextromethorphan", "drug_class": "Antitussive", "line": "Adjunct",
         "typical_role": "Suppresses dry cough", "common_side_effects": "Drowsiness, dizziness"},
    ],
    "influenza": [
        {"name": "Oseltamivir", "drug_class": "Neuraminidase inhibitor", "line": "First-line",
         "typical_role": "Shortens illness duration if started within 48h", "common_side_effects": "Nausea, vomiting"},
        {"name": "Paracetamol (Acetaminophen)", "drug_class": "Analgesic/antipyretic", "line": "First-line",
         "typical_role": "Symptom control: fever, myalgia", "common_side_effects": "Rare at normal dose"},
        {"name": "Oral rehydration / rest", "drug_class": "Supportive care", "line": "Adjunct",
         "typical_role": "Prevents dehydration", "common_side_effects": "None"},
    ],
    "type 2 diabetes": [
        {"name": "Metformin", "drug_class": "Biguanide", "line": "First-line",
         "typical_role": "Improves insulin sensitivity, lowers HbA1c", "common_side_effects": "GI upset, rare lactic acidosis"},
        {"name": "SGLT2 inhibitor (e.g. Empagliflozin)", "drug_class": "SGLT2 inhibitor", "line": "Second-line",
         "typical_role": "Lowers glucose, cardio-renal protection", "common_side_effects": "Genital infections, dehydration"},
        {"name": "GLP-1 agonist (e.g. Semaglutide)", "drug_class": "GLP-1 receptor agonist", "line": "Second-line",
         "typical_role": "Glycemic control plus weight loss", "common_side_effects": "Nausea, GI upset"},
    ],
    "hypertension": [
        {"name": "ACE inhibitor (e.g. Lisinopril)", "drug_class": "ACE inhibitor", "line": "First-line",
         "typical_role": "Lowers blood pressure, renal protection", "common_side_effects": "Dry cough, hyperkalemia"},
        {"name": "Amlodipine", "drug_class": "Calcium channel blocker", "line": "First-line",
         "typical_role": "Vasodilation, lowers BP", "common_side_effects": "Ankle swelling, flushing"},
        {"name": "Hydrochlorothiazide", "drug_class": "Thiazide diuretic", "line": "First-line",
         "typical_role": "Reduces fluid volume, lowers BP", "common_side_effects": "Electrolyte imbalance"},
    ],
    "asthma": [
        {"name": "Salbutamol (Albuterol)", "drug_class": "SABA bronchodilator", "line": "First-line",
         "typical_role": "Rapid relief of acute bronchospasm", "common_side_effects": "Tremor, tachycardia"},
        {"name": "Inhaled Corticosteroid (e.g. Budesonide)", "drug_class": "ICS", "line": "First-line (maintenance)",
         "typical_role": "Reduces airway inflammation long-term", "common_side_effects": "Oral thrush, hoarseness"},
        {"name": "Montelukast", "drug_class": "Leukotriene receptor antagonist", "line": "Adjunct",
         "typical_role": "Add-on control for persistent symptoms", "common_side_effects": "Headache, mood changes"},
    ],
    "migraine": [
        {"name": "Sumatriptan", "drug_class": "Triptan", "line": "First-line",
         "typical_role": "Aborts acute migraine attack", "common_side_effects": "Chest tightness, tingling"},
        {"name": "Ibuprofen", "drug_class": "NSAID", "line": "First-line",
         "typical_role": "Pain relief for mild-moderate attacks", "common_side_effects": "GI upset, renal risk"},
        {"name": "Propranolol", "drug_class": "Beta-blocker", "line": "Preventive", "typical_role": "Reduces frequency of recurrent migraines",
         "common_side_effects": "Fatigue, low blood pressure"},
    ],
    "bacterial pneumonia": [
        {"name": "Amoxicillin", "drug_class": "Beta-lactam antibiotic", "line": "First-line",
         "typical_role": "Targets common community-acquired pathogens", "common_side_effects": "Diarrhea, rash"},
        {"name": "Azithromycin", "drug_class": "Macrolide antibiotic", "line": "First-line (atypical coverage)",
         "typical_role": "Covers atypical organisms", "common_side_effects": "GI upset, QT prolongation risk"},
        {"name": "Doxycycline", "drug_class": "Tetracycline antibiotic", "line": "Alternative",
         "typical_role": "Used if penicillin allergy", "common_side_effects": "Photosensitivity, GI upset"},
    ],
    "urinary tract infection": [
        {"name": "Nitrofurantoin", "drug_class": "Antibiotic", "line": "First-line",
         "typical_role": "Treats uncomplicated UTI", "common_side_effects": "Nausea, headache"},
        {"name": "Trimethoprim-Sulfamethoxazole", "drug_class": "Antibiotic", "line": "First-line",
         "typical_role": "Treats uncomplicated UTI", "common_side_effects": "Rash, GI upset"},
        {"name": "Fosfomycin", "drug_class": "Antibiotic", "line": "Alternative (single-dose)",
         "typical_role": "Single-dose option for uncomplicated cases", "common_side_effects": "Diarrhea"},
    ],
    "depression": [
        {"name": "Sertraline", "drug_class": "SSRI", "line": "First-line",
         "typical_role": "Improves mood, anxiety symptoms over weeks", "common_side_effects": "Nausea, sexual dysfunction"},
        {"name": "Escitalopram", "drug_class": "SSRI", "line": "First-line",
         "typical_role": "Alternative SSRI option", "common_side_effects": "Insomnia, nausea"},
        {"name": "Cognitive Behavioral Therapy", "drug_class": "Non-pharmacological", "line": "Adjunct/First-line",
         "typical_role": "Evidence-based psychotherapy, often combined with medication", "common_side_effects": "None"},
    ],
    "anxiety disorder": [
        {"name": "Sertraline", "drug_class": "SSRI", "line": "First-line",
         "typical_role": "Long-term anxiety control", "common_side_effects": "Nausea, insomnia"},
        {"name": "Buspirone", "drug_class": "Anxiolytic (non-benzo)", "line": "Alternative",
         "typical_role": "Lower dependence risk than benzodiazepines", "common_side_effects": "Dizziness, headache"},
        {"name": "CBT", "drug_class": "Non-pharmacological", "line": "First-line (combined)",
         "typical_role": "Structured therapy for anxiety", "common_side_effects": "None"},
    ],
    "gerd": [
        {"name": "Omeprazole", "drug_class": "Proton pump inhibitor", "line": "First-line",
         "typical_role": "Reduces stomach acid production", "common_side_effects": "Headache, long-term bone risk"},
        {"name": "Ranitidine alternative (Famotidine)", "drug_class": "H2 blocker", "line": "Alternative",
         "typical_role": "Reduces acid, faster onset than PPI", "common_side_effects": "Headache, dizziness"},
        {"name": "Lifestyle modification", "drug_class": "Non-pharmacological", "line": "Adjunct",
         "typical_role": "Diet, weight, posture changes", "common_side_effects": "None"},
    ],
    "allergic rhinitis": [
        {"name": "Cetirizine", "drug_class": "Antihistamine (2nd gen)", "line": "First-line",
         "typical_role": "Reduces sneezing, itching, runny nose", "common_side_effects": "Mild drowsiness"},
        {"name": "Fluticasone nasal spray", "drug_class": "Intranasal corticosteroid", "line": "First-line",
         "typical_role": "Reduces nasal inflammation", "common_side_effects": "Nasal dryness, nosebleeds"},
        {"name": "Montelukast", "drug_class": "Leukotriene receptor antagonist", "line": "Adjunct",
         "typical_role": "Add-on for persistent symptoms", "common_side_effects": "Headache"},
    ],
    "osteoarthritis": [
        {"name": "Paracetamol (Acetaminophen)", "drug_class": "Analgesic", "line": "First-line",
         "typical_role": "First step for pain control", "common_side_effects": "Liver risk in overdose"},
        {"name": "Ibuprofen", "drug_class": "NSAID", "line": "Second-line",
         "typical_role": "Pain and inflammation control", "common_side_effects": "GI upset, renal risk"},
        {"name": "Physical therapy", "drug_class": "Non-pharmacological", "line": "Adjunct",
         "typical_role": "Maintains joint function", "common_side_effects": "None"},
    ],
    "hypothyroidism": [
        {"name": "Levothyroxine", "drug_class": "Thyroid hormone replacement", "line": "First-line",
         "typical_role": "Replaces deficient thyroid hormone", "common_side_effects": "Palpitations if over-dosed"},
        {"name": "Liothyronine (T3)", "drug_class": "Thyroid hormone replacement", "line": "Second-line",
         "typical_role": "Added when symptoms persist despite normal levothyroxine levels", "common_side_effects": "Palpitations, anxiety"},
        {"name": "Regular TSH monitoring + dose titration", "drug_class": "Supportive monitoring", "line": "Adjunct",
         "typical_role": "Keeps dosing accurate over time", "common_side_effects": "None"},
    ],
    "malaria": [
        {"name": "Artemisinin-based combination therapy (ACT)", "drug_class": "Antimalarial", "line": "First-line",
         "typical_role": "Standard treatment for uncomplicated P. falciparum malaria", "common_side_effects": "Nausea, dizziness"},
        {"name": "Chloroquine", "drug_class": "Antimalarial", "line": "Alternative (susceptible regions only)",
         "typical_role": "Used where parasite resistance is low", "common_side_effects": "GI upset, itching"},
        {"name": "Quinine + Doxycycline", "drug_class": "Antimalarial combination", "line": "Second-line",
         "typical_role": "Used for resistant strains or when ACT is unavailable", "common_side_effects": "Tinnitus, GI upset"},
    ],
    "tuberculosis": [
        {"name": "Isoniazid + Rifampicin + Pyrazinamide + Ethambutol", "drug_class": "Anti-TB combination", "line": "First-line",
         "typical_role": "Standard 6-month intensive/continuation regimen", "common_side_effects": "Liver toxicity, peripheral neuropathy"},
        {"name": "Rifapentine + Isoniazid (short-course)", "drug_class": "Anti-TB combination", "line": "Alternative (shorter regimen)",
         "typical_role": "Shorter 4-month regimen option for eligible patients", "common_side_effects": "Liver toxicity, flu-like reaction"},
        {"name": "Directly Observed Therapy (DOT)", "drug_class": "Supportive program", "line": "Adjunct",
         "typical_role": "Ensures adherence to the full regimen", "common_side_effects": "None"},
    ],
    "covid-19": [
        {"name": "Supportive care (fluids, rest, antipyretics)", "drug_class": "Supportive", "line": "First-line (mild cases)",
         "typical_role": "Manages symptoms in most mild cases", "common_side_effects": "None"},
        {"name": "Paxlovid (Nirmatrelvir/Ritonavir)", "drug_class": "Antiviral", "line": "First-line (high-risk patients)",
         "typical_role": "Reduces progression to severe disease if started early", "common_side_effects": "Altered taste, drug interactions"},
        {"name": "Molnupiravir", "drug_class": "Antiviral", "line": "Alternative (when Paxlovid contraindicated)",
         "typical_role": "Oral antiviral option for high-risk patients with drug interaction concerns", "common_side_effects": "Diarrhea, nausea"},
    ],
    "strep throat": [
        {"name": "Penicillin V", "drug_class": "Antibiotic", "line": "First-line",
         "typical_role": "Eradicates Group A Streptococcus", "common_side_effects": "GI upset, allergic reaction"},
        {"name": "Amoxicillin", "drug_class": "Antibiotic", "line": "First-line (children)",
         "typical_role": "Better-tasting alternative for pediatric use", "common_side_effects": "Diarrhea, rash"},
        {"name": "Cephalexin", "drug_class": "Antibiotic (cephalosporin)", "line": "Alternative (mild penicillin allergy)",
         "typical_role": "Used when a patient can't tolerate penicillin-class drugs", "common_side_effects": "GI upset, rash"},
    ],
    "eczema": [
        {"name": "Emollients (moisturizers)", "drug_class": "Topical barrier repair", "line": "First-line",
         "typical_role": "Maintains skin hydration, reduces flares", "common_side_effects": "None"},
        {"name": "Hydrocortisone cream", "drug_class": "Topical corticosteroid", "line": "First-line (flares)",
         "typical_role": "Reduces inflammation during flare-ups", "common_side_effects": "Skin thinning with overuse"},
        {"name": "Tacrolimus ointment", "drug_class": "Topical calcineurin inhibitor", "line": "Second-line",
         "typical_role": "Steroid-sparing option for sensitive areas or long-term use", "common_side_effects": "Burning sensation on application"},
    ],
    "acne": [
        {"name": "Topical Benzoyl Peroxide", "drug_class": "Topical antimicrobial", "line": "First-line",
         "typical_role": "Reduces acne-causing bacteria", "common_side_effects": "Dryness, irritation"},
        {"name": "Topical Adapalene", "drug_class": "Retinoid", "line": "First-line",
         "typical_role": "Normalizes skin cell turnover", "common_side_effects": "Redness, peeling"},
        {"name": "Doxycycline", "drug_class": "Oral antibiotic", "line": "Second-line (moderate-severe)",
         "typical_role": "Used for inflammatory acne", "common_side_effects": "Photosensitivity"},
    ],
}


def lookup_curated(disease_name: str):
    """Exact/substring match against the curated knowledge base (case-insensitive)."""
    if not disease_name:
        return None
    key = disease_name.strip().lower()
    if key in CURATED_TREATMENTS:
        return CURATED_TREATMENTS[key]
    for k, v in CURATED_TREATMENTS.items():
        if k in key or key in k:
            return v
    return None