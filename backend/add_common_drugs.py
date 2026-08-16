"""
Script to add common everyday drugs (Paracetamol, Cetirizine, etc.)
to the drug_repurposing_dataset.csv so they appear in the Drug → Disease Finder.
Run once from the backend directory:
    python add_common_drugs.py
"""

import pandas as pd
from pathlib import Path
import random, math

random.seed(42)

DATA_PATH = Path(__file__).parent / "app/data/drug_repurposing_dataset.csv"
df = pd.read_csv(DATA_PATH)

# ── helpers ──────────────────────────────────────────────────────────────────
def next_drug_id(df):
    ids = df["drug_id"].str.extract(r"(\d+)")[0].astype(int)
    return int(ids.max()) + 1

def make_gep():
    return str([round(random.uniform(-0.5, 1.5), 4) for _ in range(5)])

# ── New drug definitions ──────────────────────────────────────────────────────
# Each entry = (drug_name, chem_struct_abbrev, drug_class, target_proteins, gene_targets,
#               dosage_form, disease_list)
# disease_list = list of (disease_name, disease_category, symptoms, side_effects,
#                          known_treatment, clinical_trial_phase, confidence_score,
#                          drug_similarity_score, disease_severity, age_group)

NEW_DRUGS = [
    {
        "drug_name": "Paracetamol",
        "chemical_structure": "CC(=O)Nc1ccc(O)cc1",
        "drug_class": "Analgesic/Antipyretic",
        "target_proteins": "COX1;COX2",
        "gene_targets": "PTGS1;PTGS2",
        "dosage_form": "Tablet",
        "diseases": [
            ("Fever", "Infectious", "high temperature;sweating;chills",
             "nausea;liver toxicity (overdose)", "Standard Antipyretic therapy",
             "Approved", 0.9500, 0.5100, 2, "Adult"),
            ("Headache", "Neurological", "throbbing pain;sensitivity to light;nausea",
             "rash;liver toxicity (overdose)", "Standard Analgesic therapy",
             "Approved", 0.9200, 0.4800, 2, "Adult"),
            ("Migraine", "Neurological", "severe headache;nausea;visual aura",
             "liver toxicity (overdose)", "Standard Neurological therapy",
             "Phase 3", 0.8100, 0.4400, 3, "Adult"),
            ("Osteoarthritis", "Musculoskeletal", "joint pain;stiffness;swelling",
             "liver toxicity (overdose);rash", "Standard Musculoskeletal therapy",
             "Approved", 0.8700, 0.4600, 3, "Elderly"),
            ("Back Pain", "Musculoskeletal", "lower back pain;muscle stiffness;limited mobility",
             "liver toxicity (overdose)", "Standard Analgesic therapy",
             "Approved", 0.8500, 0.4500, 2, "Adult"),
            ("Dental Pain", "Musculoskeletal", "toothache;jaw pain;gum swelling",
             "liver toxicity (overdose)", "Standard Analgesic therapy",
             "Approved", 0.8300, 0.4700, 2, "Pediatric"),
            ("Menstrual Cramps", "Endocrine", "pelvic pain;bloating;lower back pain",
             "liver toxicity (overdose)", "Standard Endocrine therapy",
             "Approved", 0.8200, 0.4300, 2, "Adult"),
            ("Common Cold", "Infectious", "runny nose;sore throat;fever;fatigue",
             "liver toxicity (overdose)", "Standard Infectious therapy",
             "Approved", 0.8800, 0.5000, 1, "Pediatric"),
        ],
    },
    {
        "drug_name": "Cetirizine",
        "chemical_structure": "OC(=O)CN1CCN(CC1)c1ccc(Cl)cc1",
        "drug_class": "Antihistamine",
        "target_proteins": "H1R",
        "gene_targets": "HRH1",
        "dosage_form": "Tablet",
        "diseases": [
            ("Allergic Rhinitis", "Respiratory", "sneezing;runny nose;itchy eyes;nasal congestion",
             "drowsiness;dry mouth", "Standard Respiratory therapy",
             "Approved", 0.9300, 0.5500, 2, "Adult"),
            ("Urticaria", "Dermatological", "hives;itching;skin redness;swelling",
             "drowsiness;dry mouth", "Standard Dermatological therapy",
             "Approved", 0.9100, 0.5200, 2, "Adult"),
            ("Atopic Dermatitis", "Dermatological", "itchy skin;dry skin;rash;redness",
             "drowsiness;headache", "Standard Dermatological therapy",
             "Phase 3", 0.7800, 0.4500, 2, "Pediatric"),
            ("Hay Fever", "Respiratory", "sneezing;itchy eyes;runny nose;nasal congestion",
             "drowsiness;dry mouth", "Standard Respiratory therapy",
             "Approved", 0.9200, 0.5300, 2, "Adult"),
            ("Chronic Sinusitis", "Respiratory", "nasal congestion;facial pain;postnasal drip",
             "drowsiness;dry mouth", "Standard Respiratory therapy",
             "Phase 3", 0.6900, 0.4000, 2, "Adult"),
            ("Food Allergy", "Immunological", "skin rash;swelling;itching;hives",
             "drowsiness", "Standard Immunological therapy",
             "Phase 2", 0.7500, 0.4200, 3, "Pediatric"),
        ],
    },
    {
        "drug_name": "Pantoprazole",
        "chemical_structure": "CC1=C(OC(F)(F)F)C=CN=C1CS(=O)c1nc2cc(OC)c(OC)cc2[nH]1",
        "drug_class": "PPI",
        "target_proteins": "H+K+ATPase",
        "gene_targets": "ATP4A",
        "dosage_form": "Tablet",
        "diseases": [
            ("Gastroesophageal Reflux Disease", "Gastrointestinal",
             "heartburn;acid regurgitation;chest pain",
             "headache;diarrhea;nausea", "Standard Gastrointestinal therapy",
             "Approved", 0.9400, 0.5700, 2, "Adult"),
            ("Peptic Ulcer", "Gastrointestinal", "abdominal pain;nausea;vomiting;bloating",
             "headache;diarrhea", "Standard Gastrointestinal therapy",
             "Approved", 0.9200, 0.5400, 3, "Adult"),
            ("Gastritis", "Gastrointestinal", "stomach pain;nausea;bloating;indigestion",
             "headache;diarrhea", "Standard Gastrointestinal therapy",
             "Approved", 0.9000, 0.5200, 2, "Adult"),
            ("Zollinger-Ellison Syndrome", "Gastrointestinal",
             "severe abdominal pain;diarrhea;weight loss",
             "headache;hypomagnesemia", "Standard Gastrointestinal therapy",
             "Approved", 0.8600, 0.5000, 4, "Adult"),
        ],
    },
    {
        "drug_name": "Ciprofloxacin",
        "chemical_structure": "OC(=O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O",
        "drug_class": "Fluoroquinolone",
        "target_proteins": "DNA Gyrase;Topoisomerase IV",
        "gene_targets": "GYRB;PARC",
        "dosage_form": "Tablet",
        "diseases": [
            ("Urinary Tract Infection", "Infectious", "burning urination;frequent urination;pelvic pain",
             "nausea;diarrhea;tendon rupture", "Standard Infectious therapy",
             "Approved", 0.9500, 0.5600, 2, "Adult"),
            ("Pneumonia", "Respiratory", "cough;fever;shortness of breath;chest pain",
             "nausea;diarrhea;tendon rupture", "Standard Respiratory therapy",
             "Approved", 0.8800, 0.5000, 3, "Adult"),
            ("Typhoid Fever", "Infectious", "high fever;abdominal pain;weakness;rose spots",
             "nausea;diarrhea", "Standard Infectious therapy",
             "Approved", 0.9100, 0.5300, 3, "Adult"),
            ("Bacterial Gastroenteritis", "Gastrointestinal",
             "diarrhea;vomiting;abdominal pain;fever",
             "nausea;diarrhea;tendon rupture", "Standard Gastrointestinal therapy",
             "Approved", 0.8700, 0.4900, 2, "Adult"),
            ("Skin Infection", "Dermatological", "redness;swelling;pus;warmth",
             "nausea;diarrhea", "Standard Dermatological therapy",
             "Phase 3", 0.8200, 0.4600, 2, "Adult"),
        ],
    },
    {
        "drug_name": "Salbutamol",
        "chemical_structure": "CC(C)(C)NCC(O)c1cc(O)c(O)cc1CO",
        "drug_class": "Beta2-Agonist",
        "target_proteins": "ADRB2",
        "gene_targets": "ADRB2",
        "dosage_form": "Inhaler",
        "diseases": [
            ("Asthma", "Respiratory", "wheezing;shortness of breath;chest tightness;cough",
             "tremors;palpitations;headache", "Standard Respiratory therapy",
             "Approved", 0.9700, 0.6200, 3, "Pediatric"),
            ("COPD", "Respiratory", "chronic cough;shortness of breath;wheezing;mucus",
             "tremors;palpitations", "Standard Respiratory therapy",
             "Approved", 0.9200, 0.5800, 4, "Elderly"),
            ("Bronchospasm", "Respiratory", "sudden shortness of breath;wheezing;cough",
             "tremors;palpitations;headache", "Standard Respiratory therapy",
             "Approved", 0.9500, 0.6000, 3, "Adult"),
            ("Exercise-Induced Bronchospasm", "Respiratory",
             "cough;wheezing;shortness of breath after exercise",
             "tremors;palpitations", "Standard Respiratory therapy",
             "Approved", 0.9000, 0.5500, 2, "Pediatric"),
        ],
    },
    {
        "drug_name": "Amoxicillin-Clavulanate",
        "chemical_structure": "CC1(C)SC2C(NC(=O)C(N)c3ccccc3)C(=O)N2C1C(=O)O",
        "drug_class": "Beta-lactam Combination",
        "target_proteins": "PBP1;PBP2;Beta-lactamase",
        "gene_targets": "PENA;PENB;TEM",
        "dosage_form": "Tablet",
        "diseases": [
            ("Sinusitis", "Respiratory", "facial pain;nasal congestion;headache;fever",
             "diarrhea;nausea;rash", "Standard Respiratory therapy",
             "Approved", 0.9100, 0.5400, 2, "Adult"),
            ("Otitis Media", "Infectious", "ear pain;hearing loss;fever;irritability",
             "diarrhea;nausea;rash", "Standard Infectious therapy",
             "Approved", 0.9300, 0.5600, 2, "Pediatric"),
            ("Community-Acquired Pneumonia", "Respiratory",
             "cough;fever;shortness of breath;chest pain",
             "diarrhea;nausea", "Standard Respiratory therapy",
             "Approved", 0.8700, 0.5000, 3, "Adult"),
            ("Cellulitis", "Dermatological", "skin redness;warmth;swelling;tenderness",
             "diarrhea;nausea;rash", "Standard Dermatological therapy",
             "Approved", 0.8900, 0.5200, 2, "Adult"),
        ],
    },
    {
        "drug_name": "Metronidazole",
        "chemical_structure": "Cc1ncc([N+](=O)[O-])n1CCO",
        "drug_class": "Nitroimidazole",
        "target_proteins": "DNA;Ferredoxin",
        "gene_targets": "DNAA;FDXR",
        "dosage_form": "Tablet",
        "diseases": [
            ("Bacterial Vaginosis", "Infectious", "abnormal discharge;odor;itching",
             "nausea;metallic taste;headache", "Standard Infectious therapy",
             "Approved", 0.9400, 0.5700, 2, "Adult"),
            ("H. pylori Infection", "Gastrointestinal",
             "abdominal pain;bloating;nausea;vomiting",
             "nausea;metallic taste;diarrhea", "Standard Gastrointestinal therapy",
             "Approved", 0.9000, 0.5300, 3, "Adult"),
            ("Giardiasis", "Infectious", "diarrhea;abdominal cramps;nausea;fatigue",
             "nausea;metallic taste;headache", "Standard Infectious therapy",
             "Approved", 0.9200, 0.5500, 2, "Pediatric"),
            ("Amoebic Dysentery", "Infectious", "bloody diarrhea;abdominal pain;fever",
             "nausea;metallic taste;dizziness", "Standard Infectious therapy",
             "Approved", 0.9100, 0.5400, 3, "Adult"),
            ("Dental Abscess", "Infectious", "toothache;swelling;fever;bad taste in mouth",
             "nausea;metallic taste", "Standard Infectious therapy",
             "Approved", 0.8800, 0.5100, 2, "Adult"),
        ],
    },
    {
        "drug_name": "Levocetirizine",
        "chemical_structure": "OC(=O)CN1CCN(CC1)c1ccc(Cl)cc1",
        "drug_class": "Antihistamine",
        "target_proteins": "H1R",
        "gene_targets": "HRH1",
        "dosage_form": "Tablet",
        "diseases": [
            ("Allergic Rhinitis", "Respiratory", "sneezing;runny nose;itchy eyes;nasal congestion",
             "drowsiness;headache;dry mouth", "Standard Respiratory therapy",
             "Approved", 0.9400, 0.5600, 2, "Adult"),
            ("Chronic Urticaria", "Dermatological", "hives;itching;skin redness;swelling",
             "drowsiness;headache", "Standard Dermatological therapy",
             "Approved", 0.9200, 0.5400, 2, "Adult"),
            ("Atopic Dermatitis", "Dermatological", "itchy skin;dry skin;rash;redness",
             "drowsiness;dry mouth", "Standard Dermatological therapy",
             "Phase 3", 0.8100, 0.4700, 2, "Pediatric"),
        ],
    },
    {
        "drug_name": "Montelukast",
        "chemical_structure": "OC(=O)CC(SCC1(CC(c2ccc(Cl)cc2)c2ccccc2)CC1)(CC1CC1)c1ccc2ccccc2c1",
        "drug_class": "Leukotriene Receptor Antagonist",
        "target_proteins": "CysLT1",
        "gene_targets": "CYSLTR1",
        "dosage_form": "Tablet",
        "diseases": [
            ("Asthma", "Respiratory", "wheezing;shortness of breath;chest tightness;cough",
             "headache;abdominal pain;behavioral changes", "Standard Respiratory therapy",
             "Approved", 0.9000, 0.5400, 3, "Pediatric"),
            ("Allergic Rhinitis", "Respiratory", "sneezing;runny nose;itchy eyes;nasal congestion",
             "headache;abdominal pain", "Standard Respiratory therapy",
             "Approved", 0.8800, 0.5200, 2, "Adult"),
            ("Exercise-Induced Bronchoconstriction", "Respiratory",
             "wheezing;cough;shortness of breath after exercise",
             "headache;abdominal pain", "Standard Respiratory therapy",
             "Approved", 0.8500, 0.5000, 2, "Adult"),
        ],
    },
    {
        "drug_name": "Diclofenac",
        "chemical_structure": "OC(=O)Cc1ccccc1Nc1c(Cl)cccc1Cl",
        "drug_class": "NSAID",
        "target_proteins": "COX1;COX2",
        "gene_targets": "PTGS1;PTGS2",
        "dosage_form": "Tablet",
        "diseases": [
            ("Osteoarthritis", "Musculoskeletal", "joint pain;stiffness;swelling;reduced mobility",
             "GI bleeding;hypertension;liver toxicity", "Standard Musculoskeletal therapy",
             "Approved", 0.9100, 0.5500, 3, "Elderly"),
            ("Rheumatoid Arthritis", "Autoimmune", "joint pain;stiffness;swelling;fatigue",
             "GI bleeding;hypertension", "Standard Autoimmune therapy",
             "Approved", 0.8900, 0.5300, 3, "Adult"),
            ("Ankylosing Spondylitis", "Musculoskeletal", "back pain;stiffness;fatigue",
             "GI bleeding;hypertension", "Standard Musculoskeletal therapy",
             "Approved", 0.8700, 0.5100, 3, "Adult"),
            ("Menstrual Cramps", "Endocrine", "pelvic pain;bloating;lower back pain",
             "GI irritation;nausea", "Standard Endocrine therapy",
             "Approved", 0.9000, 0.5400, 2, "Adult"),
            ("Migraine", "Neurological", "severe headache;nausea;visual aura;vomiting",
             "GI irritation;hypertension", "Standard Neurological therapy",
             "Phase 3", 0.7800, 0.4600, 3, "Adult"),
        ],
    },
    {
        "drug_name": "Ranitidine",
        "chemical_structure": "CNC(=C[N+](=O)[O-])NCCSCc1ccc(CN(C)C)o1",
        "drug_class": "H2 Blocker",
        "target_proteins": "H2R",
        "gene_targets": "HRH2",
        "dosage_form": "Tablet",
        "diseases": [
            ("Peptic Ulcer", "Gastrointestinal", "abdominal pain;nausea;vomiting;bloating",
             "headache;dizziness", "Standard Gastrointestinal therapy",
             "Approved", 0.8800, 0.5100, 3, "Adult"),
            ("Gastroesophageal Reflux Disease", "Gastrointestinal",
             "heartburn;acid regurgitation;chest pain",
             "headache;dizziness;constipation", "Standard Gastrointestinal therapy",
             "Approved", 0.8600, 0.4900, 2, "Adult"),
            ("Gastritis", "Gastrointestinal", "stomach pain;nausea;bloating;indigestion",
             "headache;dizziness", "Standard Gastrointestinal therapy",
             "Approved", 0.8400, 0.4700, 2, "Adult"),
        ],
    },
    {
        "drug_name": "Vitamin D3",
        "chemical_structure": "OCC(CCC(C)(C)O)CC",
        "drug_class": "Vitamin/Supplement",
        "target_proteins": "VDR;CYP27B1",
        "gene_targets": "VDR;CYP27B1",
        "dosage_form": "Capsule",
        "diseases": [
            ("Vitamin D Deficiency", "Endocrine", "bone pain;muscle weakness;fatigue;depression",
             "hypercalcemia (overdose)", "Standard Endocrine therapy",
             "Approved", 0.9600, 0.6300, 2, "Elderly"),
            ("Osteoporosis", "Musculoskeletal", "bone pain;fractures;loss of height;back pain",
             "hypercalcemia (overdose)", "Standard Musculoskeletal therapy",
             "Approved", 0.9200, 0.5900, 3, "Elderly"),
            ("Rickets", "Musculoskeletal", "bone deformities;delayed growth;muscle weakness",
             "hypercalcemia (overdose)", "Standard Musculoskeletal therapy",
             "Approved", 0.9400, 0.6100, 3, "Pediatric"),
            ("Type 2 Diabetes", "Metabolic", "increased thirst;frequent urination;fatigue;blurred vision",
             "hypercalcemia (overdose)", "Standard Metabolic therapy",
             "Phase 2", 0.5500, 0.3500, 3, "Adult"),
        ],
    },
    {
        "drug_name": "Zinc Sulfate",
        "chemical_structure": "O=S(=O)([O-])[O-].[Zn+2]",
        "drug_class": "Mineral Supplement",
        "target_proteins": "MT1A;MT2A",
        "gene_targets": "MT1A;MT2A",
        "dosage_form": "Tablet",
        "diseases": [
            ("Common Cold", "Infectious", "runny nose;sore throat;fever;fatigue",
             "nausea;vomiting (high dose)", "Standard Infectious therapy",
             "Phase 3", 0.7500, 0.4500, 1, "Adult"),
            ("Zinc Deficiency", "Metabolic", "hair loss;poor wound healing;taste loss;diarrhea",
             "nausea;vomiting (high dose)", "Standard Metabolic therapy",
             "Approved", 0.9200, 0.5800, 2, "Adult"),
            ("Diarrhea", "Gastrointestinal", "loose stools;abdominal cramps;nausea;dehydration",
             "nausea;vomiting (high dose)", "Standard Gastrointestinal therapy",
             "Approved", 0.8800, 0.5400, 2, "Pediatric"),
            ("Acne", "Dermatological", "pimples;blackheads;skin redness;oily skin",
             "nausea;stomach upset", "Standard Dermatological therapy",
             "Phase 3", 0.7000, 0.4300, 2, "Adult"),
        ],
    },
]

# ── Build new rows ────────────────────────────────────────────────────────────
next_id = next_drug_id(df)
new_rows = []

for drug in NEW_DRUGS:
    for disease_info in drug["diseases"]:
        (disease_name, disease_category, symptoms, side_effects,
         known_treatment, clinical_trial_phase, confidence_score,
         drug_similarity_score, disease_severity, age_group) = disease_info

        disease_id = f"DOID:{''.join(c for c in disease_name if c.isalpha())[:6].upper()}"

        row = {
            "drug_id": f"DB{next_id:05d}",
            "drug_name": drug["drug_name"],
            "chemical_structure": drug["chemical_structure"],
            "drug_class": drug["drug_class"],
            "target_proteins": drug["target_proteins"],
            "gene_targets": drug["gene_targets"],
            "disease_id": disease_id,
            "disease_name": disease_name,
            "disease_category": disease_category,
            "symptoms": symptoms,
            "gene_expression_profile": make_gep(),
            "pathway": f"Standard {disease_category} pathway",
            "known_treatment": known_treatment,
            "repurposed_label": 0,
            "confidence_score": confidence_score,
            "clinical_trial_phase": clinical_trial_phase,
            "side_effects": side_effects,
            "drug_similarity_score": drug_similarity_score,
            "disease_severity": disease_severity,
            "age_group": age_group,
            "dosage_form": drug["dosage_form"],
        }
        new_rows.append(row)
        next_id += 1

new_df = pd.DataFrame(new_rows)
combined = pd.concat([df, new_df], ignore_index=True)
combined.to_csv(DATA_PATH, index=False)

added_drugs = sorted(set(r["drug_name"] for r in new_rows))
print(f"✅ Added {len(new_rows)} new rows for {len(added_drugs)} new drugs:")
for d in added_drugs:
    count = sum(1 for r in new_rows if r["drug_name"] == d)
    print(f"   • {d} ({count} disease entries)")
print(f"\nTotal dataset rows: {len(combined)}")
print(f"Total unique drugs: {combined['drug_name'].nunique()}")
