# SV OncoPredict AI — Complete Project Documentation

> **Medical Disclaimer:** SV OncoPredict AI is an educational and clinical decision-support simulation. It does **not** diagnose cancer, prescribe treatment, or replace evaluation by a licensed physician or oncologist.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Architecture & Data Flow](#2-architecture--data-flow)
3. [File-by-File Codebase Reference](#3-file-by-file-codebase-reference)
4. [Prediction Model Methodology](#4-prediction-model-methodology)
5. [Oncology Knowledge Base](#5-oncology-knowledge-base)
6. [REST API Specification](#6-rest-api-specification)
7. [PDF Report Generator & Per-Module Printing](#7-pdf-report-generator--per-module-printing)
8. [Frontend User Guide](#8-frontend-user-guide)
9. [Cross-Platform Setup, Deployment & Testing](#9-cross-platform-setup-deployment--testing)

---

## 1. System Overview

**SV OncoPredict AI** is a zero-dependency, cross-platform full-stack oncology intelligence web application built with Python 3 (standard library) and vanilla HTML5/CSS3/ES6 JavaScript. It unifies four interactive clinical and educational modules:

1. **AI Risk Predictor** — Multi-factor cancer risk stratification with Explainable AI (XAI) factor attribution, carcinogen synergy alerts, personalized screening recommendations, and symptom/biomarker triage.
2. **Cancer Types & How They Come** — Searchable encyclopedia of 12 major cancers explaining cellular origins, 4-step pathogenesis progression, common causes, early/late warning symptoms, screening criteria, and precision biomarkers.
3. **Prevention & Simulator** — Evidence-based primary prevention pillars, routine screening schedule matrix, and an interactive counterfactual **"What-If" Prevention Simulator** that quantifies risk reductions from protective lifestyle changes.
4. **Treatment Suggestions** — Stage-stratified treatment pathway explorer (`Localized`, `Locally Advanced`, `Metastatic / Systemic`) per cancer type alongside explanations of core oncology modalities.

---

## 2. Architecture & Data Flow

The backend uses Python's `ThreadingHTTPServer` (`server.py`) to serve static assets and handle JSON/PDF REST endpoints. The frontend (`static/app.js`) communicates with the backend asynchronously and retains an embedded fallback dataset (`static/data.js`) and client-side fallback estimators so the interface remains responsive even offline.

```mermaid
flowchart LR
    U["Browser UI (index.html + app.js)"] -->|"GET / & static assets"| S["HTTP Server (server.py)"]
    U -->|"GET /api/knowledge"| S
    U -->|"POST /api/predict"| S
    U -->|"POST /api/simulate"| S
    U -->|"POST /api/export-pdf"| S

    S --> KB["knowledge_base.py"]
    S --> ME["model_engine.py"]
    S --> PDF["report_pdf.py"]
    PDF --> KB
    ME --> KB
```

---

## 3. File-by-File Codebase Reference

| File | Purpose | Key Symbols / Components |
| :--- | :--- | :--- |
| `server.py` | Cross-platform HTTP server & REST API | `OncoHandler`, `apply_counterfactual_changes`, `run_server` |
| `model_engine.py` | 3-layer cancer risk prediction & triage engine | `predict_cancer_risk`, `_compute_bmi`, `_tier_for_score`, `_sigmoid` |
| `knowledge_base.py` | Structured oncology dataset | `CANCER_TYPES`, `PREVENTION_PLAYBOOK`, `TREATMENT_MODALITIES` |
| `report_pdf.py` | Zero-dependency A4 PDF 1.4 report builder | `build_detailed_pdf_report`, `_PDFCanvas` |
| `static/index.html` | 4-view responsive SPA layout | `#view-predictor`, `#view-cancers`, `#view-prevention`, `#view-treatments` |
| `static/styles.css` | Design system, dark/light theme, mobile & print CSS | `@media (max-width: 768px)`, `@media print` (active module only) |
| `static/data.js` | Client-side synced oncology data & quick presets | `window.ONCO_DATA` (`low`, `smoker_radon`, `brca`, `triage`) |
| `static/app.js` | UI state, API integration, SVG gauge, fallback PDF | `runPrediction`, `runSimulation`, `exportReport`, `printModule` |
| `tests/test_model.py` | Automated unit & live HTTP integration tests | `TestKnowledgeBase`, `TestModelEngine`, `TestHttpServer` |
| `run.bat` / `run.sh` | Windows & macOS/Linux launch scripts | Invokes `server.py` with optional CLI flags |

---

## 4. Prediction Model Methodology

`predict_cancer_risk(raw_input)` in `model_engine.py` evaluates normalized patient inputs across three analytical layers:

### 4.1 Input Domains & Normalization
- **Demographics & Biometrics:** `age` (clamped `18–95`), `sex` (`female` or `male`), `height_cm` & `weight_kg` (or direct `bmi`, clamped `13.0–60.0`).
- **Lifestyle & Environment:** `smoking_status` (`never`, `secondhand`, `former`, `current`), `pack_years` (`0–120`, forced to `0` if `never`), `alcohol_units_week` (`0–60`), `exercise_minutes_week` (`0–600`), `diet_quality` (`high_fiber`, `moderate`, `poor`), `processed_meat_freq` (`rare`, `occasional`, `daily`), `sun_exposure` (`low`, `moderate`, `high`), `sunburns_history` (`0–20`), `fair_skin`, and `occupational_hazards` (`asbestos`, `radon`, `benzene`, `radiation`, `air_pollution`).
- **Infections & Immunizations:** `infections` (`hpv`, `hbv_hcv`, `h_pylori`) and `vaccinations` (`hpv_vaccine`, `hbv_vaccine`).
- **Family History & Genetics:** First-degree family history (`breast`, `colorectal`, `lung`, `prostate`, `melanoma`, `pancreatic`) and germline mutations (`brca`, `lynch`, `tp53`).
- **Clinical Symptoms & Lab Biomarkers:** Active red-flag symptoms (`hemoptysis`, `weight_loss`, `breast_lump`, `rectal_bleeding`, `mole_change`, `abnormal_bleeding`, `jaundice`, `oral_ulcer`, `dysphagia`), `up_to_date_screenings`, and optional markers (`psa`, `cea`, `afp`, `crp`).

### 4.2 Scoring Layers
1. **Epidemiological Log-Odds Baseline:**
   - Maintains site-specific logit accumulators for 10 cancer pathways (`lung`, `breast`, `colorectal`, `prostate`, `melanoma`, `cervical`, `liver`, `stomach`, `pancreatic`, `oral`).
   - Filters sex-specific pathways automatically (excludes `cervical` for males and `prostate` for females).
   - Converts final site logits via logistic sigmoid `_sigmoid(logit) * 100.0` clamped to `[2.0, 95.0]`.
2. **Non-Linear Carcinogen Interaction Tree:**
   - Explicitly flags synergistic exposures that compound beyond additive risk:
     - **Smoking (current/former) + Asbestos** (critical severity lung synergy)
     - **Smoking (current/former) + Radon** (high severity lung synergy)
     - **Current Smoking + Heavy Alcohol (`>=14 units/wk`)** (high severity oral/mucosal synergy)
     - **Chronic HBV/HCV + Alcohol (`>=10 units/wk`)** (high severity hepatic synergy)
3. **Bayesian Symptom & Biomarker Triage:**
   - Elevates site-specific logits and `triage_flags` when active red-flag symptoms or elevated biomarkers (`PSA >= 4.0`, `CEA > 5.0`, `AFP > 20.0`, `hs-CRP > 10.0`) are reported.
   - Assigns clinical triage urgency:
     - `Prompt Diagnostic Evaluation Recommended` (`>=2` triage flags, or `1` flag with overall score `>=55`)
     - `Timely Clinical Assessment Advised` (`1` triage flag)
     - `Enhanced Preventive Screening & Risk Reduction` (no flags, overall score `>=50`)
     - `Routine Prevention & Age-Appropriate Screening` (baseline/low-moderate profile)

### 4.3 Risk Index Tiers & XAI Attribution
- **Overall Risk Index:** `clamp(12.0 + sum(feature_attributions), 4.0, 96.0)`.
- **Risk Tier Mapping (`_tier_for_score`):**
  - `0.0 – 23.9`: **Low**
  - `24.0 – 44.9`: **Moderate**
  - `45.0 – 67.9`: **Elevated**
  - `68.0 – 100.0`: **High Priority**
- **Explainable AI (XAI):** Returns `feature_attributions` sorted by absolute point impact, distinguishing positive risk drivers (`+pts`) from protective offsets (`-pts`).

---

## 5. Oncology Knowledge Base

`knowledge_base.py` structures curated clinical education content across three datasets:

- **`CANCER_TYPES` (12 cancer profiles):**
  1. Lung Cancer (NSCLC & SCLC)
  2. Breast Cancer
  3. Colorectal Cancer
  4. Prostate Cancer
  5. Skin Cancer (Melanoma & Non-Melanoma)
  6. Cervical Cancer
  7. Liver Cancer (Hepatocellular Carcinoma)
  8. Stomach (Gastric) Cancer
  9. Pancreatic Cancer (PDAC)
  10. Leukemia (AML, CML, ALL, CLL)
  11. Lymphoma (Hodgkin & Non-Hodgkin)
  12. Oral & Oropharyngeal Cancer

  Each record includes `id`, `name`, `category`, `system`, `summary`, a 4-step `how_it_comes` pathogenesis progression, `common_causes`, `symptoms`, `screening`, `biomarkers`, and `treatments` across `localized`, `locally_advanced`, and `metastatic` stages.

- **`PREVENTION_PLAYBOOK`:**
  - `primary`: 5 evidence-based pillars (Tobacco cessation, Metabolic health & physical activity, High-fiber diet & alcohol limits, Cancer-preventing vaccines & *H. pylori* eradication, UV photoprotection & radon/PPE control).
  - `screening_schedule`: 7 routine screening rows (Cervical, Breast, Colorectal, Lung, Prostate, Liver, Skin/Melanoma).

- **`TREATMENT_MODALITIES`:** 6 core modalities (`surgery`, `radiation`, `chemotherapy`, `immunotherapy`, `targeted`, `endocrine`).

---

## 6. REST API Specification

Base URL (default): `http://127.0.0.1:8000`

### `GET /api/health`
Returns server health status.
```json
{
  "status": "ok",
  "service": "SV OncoPredict AI"
}
```

### `GET /api/knowledge`
Returns the full `cancer_types`, `prevention`, and `treatment_modalities` datasets.

### `POST /api/predict`
Runs the multi-layer risk assessment on a patient profile JSON body.

**Example Request:**
```json
{
  "age": 54,
  "sex": "male",
  "height_cm": 176,
  "weight_kg": 86,
  "smoking_status": "current",
  "pack_years": 25,
  "alcohol_units_week": 10,
  "exercise_minutes_week": 60,
  "occupational_hazards": ["radon"],
  "family_history": ["lung"],
  "symptoms": []
}
```

**Response Fields:**
- `overall_risk_index` (`float`), `risk_tier` (`string`), `relative_risk_multiplier` (`float`)
- `triage_level` (`string`), `triage_summary` (`string`), `triage_flags` (`string[]`)
- `bmi` (`float`)
- `cancer_breakdown` (`object[]` sorted descending by `score`)
- `feature_attributions` (`object[]` sorted descending by `abs(points)`)
- `interaction_alerts` (`object[]`)
- `prevention_recommendations` (`object[]`)
- `screening_checklist` (`object[]`)

### `POST /api/simulate`
Runs counterfactual "What-If" prevention simulation comparing baseline profile vs. toggled interventions (`quit_smoking`, `zero_alcohol`, `healthy_bmi`, `regular_exercise`, `high_fiber_diet`, `vaccinations`, `uv_protection`).

**Request Body:**
```json
{
  "profile": { "age": 55, "sex": "male", "smoking_status": "current", "pack_years": 25 },
  "modifications": { "quit_smoking": true, "regular_exercise": true }
}
```

**Response Body:**
```json
{
  "baseline_score": 49.3,
  "baseline_tier": "Elevated",
  "simulated_score": 30.8,
  "simulated_tier": "Moderate",
  "score_reduction": 18.5,
  "simulated_result": { "..." : "..." }
}
```

### `POST /api/export-pdf`
Generates and returns a downloadable multi-page A4 PDF (`Content-Type: application/pdf`, `Content-Disposition: attachment; filename="SV-OncoPredict-Detailed-Report-YYYY-MM-DD.pdf"`).

---

## 7. PDF Report Generator & Per-Module Printing

### Multi-Page PDF Export (`report_pdf.py`)
`build_detailed_pdf_report(profile, prediction)` constructs a valid PDF 1.4 binary stream using standard Type1 Helvetica/Helvetica-Bold fonts with automatic page breaks and Latin-1 character normalization. Each report includes:
1. Executive Risk Assessment & Triage Summary
2. Patient Clinical & Exposure Profile
3. Non-Linear Carcinogen Synergy Alerts (when present)
4. Cancer-Type Specific Risk Breakdown
5. Explainable AI (XAI) Factor Attributions
6. Personalized Screening & Prevention Plan
7. Pathogenesis ("How It Commonly Develops"), Common Causes, Key Biomarkers, and Stage-Stratified Treatment Suggestions for the top 3 focus cancers

If the frontend cannot reach `/api/export-pdf`, `buildClientFallbackPdf` in `static/app.js` generates a valid single-page PDF locally in the browser.

### Per-Module Printing (`@media print` in `static/styles.css`)
Print output is strictly scoped to the **currently active module** (`.view-section:not(.active) { display: none !important; }`):
- **AI Risk Predictor (`Print Risk Module`):** Hides the intake form and navigation chrome, printing the complete clinical risk results, synergy alerts, cancer breakdown, XAI drivers, and screening/prevention plan.
- **Cancer Types (`Print Selected Cancer Guide`):** Hides the search bar and left-hand cancer list, printing only the currently selected cancer's detailed pathogenesis, causes, symptoms, screening, and biomarkers.
- **Prevention (`Print Prevention Plan`):** Prints the What-If comparison, 5 primary prevention pillars, and routine screening schedule matrix.
- **Treatments (`Print Treatment Guide`):** Prints the selected cancer's stage-stratified treatment pathway and core oncology modalities.

---

## 8. Frontend User Guide

1. **AI Risk Predictor:**
   - Use **Quick Clinical Profiles** (`Healthy Baseline`, `Smoker + Radon Synergy`, `Hereditary BRCA Profile`, `Active Red-Flag Triage`) or step through the 5 intake tabs (`1. Biometrics`, `2. Lifestyle & Env`, `3. Infections & Vax`, `4. Family & Genes`, `5. Symptoms & Labs`).
   - Click **Run Ensemble Prediction** to refresh the SVG Risk Gauge, verify the `Ensemble Updated ✓` confirmation badge, and inspect `How it comes` or `Treatments` directly from any cancer row.
2. **Cancer Types & How They Come:**
   - Search by cancer name, cause (`HPV`, `BRCA`, `radon`, `H. pylori`, `asbestos`), symptom, or biomarker, and filter by category (`Carcinoma`, `Hematologic`, `Melanoma / Carcinoma`).
3. **Prevention & Simulator:**
   - Toggle protective changes in the **What-If Simulator** to see real-time baseline vs. simulated risk scores calculated against your current intake profile.
4. **Treatment Suggestions:**
   - Select any of the 12 cancer types and toggle between `Localized`, `Locally Advanced`, and `Metastatic / Systemic` stages.
5. **Theme & Accessibility:**
   - Toggle **Light / Dark Mode** in the top navigation bar (persisted in `localStorage`).

---

## 9. Cross-Platform Setup, Deployment & Testing

### Prerequisites
- **Python 3.9+** (tested on Python 3.11.5; uses standard library only—no `pip install` required).
- Any modern browser on **Windows, macOS, Linux, iOS, or Android**.

### Launching the Application
- **Windows:**
  ```powershell
  run.bat
  ```
  or:
  ```powershell
  python server.py
  ```
- **macOS / Linux:**
  ```bash
  chmod +x run.sh
  ./run.sh
  ```
  or:
  ```bash
  python3 server.py
  ```
- **Custom Host / Port (e.g., expose on local network):**
  ```bash
  python server.py --host 0.0.0.0 --port 8080
  ```
  Environment variables `HOST` and `PORT` are also supported.

### Running the Automated Test Suite
```bash
python -m unittest discover -s tests -v
```
The test suite in `tests/test_model.py` validates:
- Knowledge base completeness across all 12 cancers, prevention pillars, screening rows, and treatment modalities.
- Monotonicity between low-risk and high-risk profiles and multi-factor carcinogen synergy detection.
- Sex-specific filtering for prostate and cervical pathways.
- Red-flag symptom and biomarker triage elevation.
- Counterfactual simulation risk reduction.
- Multi-page PDF binary output (`%PDF-1.4` ... `%%EOF`) and live HTTP endpoints (`GET /`, `/api/health`, `/api/knowledge`, `POST /api/predict`, `POST /api/simulate`, `POST /api/export-pdf`).
