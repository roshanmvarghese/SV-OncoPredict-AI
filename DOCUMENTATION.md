# SV OncoPredict AI — Complete Project Documentation

> **Medical Disclaimer:** SV OncoPredict AI is an educational and clinical decision-support simulation. It does **not** diagnose cancer, prescribe treatment, or replace evaluation by a licensed physician or oncologist.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Architecture & Data Flow](#2-architecture--data-flow)
3. [File-by-File Codebase Reference](#3-file-by-file-codebase-reference)
4. [Prediction Model Methodology](#4-prediction-model-methodology)
5. [AI Oncology Chat Assistant](#5-ai-oncology-chat-assistant)
6. [Oncology Knowledge Base](#6-oncology-knowledge-base)
7. [REST API Specification](#7-rest-api-specification)
8. [PDF Report Generator & Per-Module Printing](#8-pdf-report-generator--per-module-printing)
9. [Frontend UI, Mobile Ergonomics & Brand Logo](#9-frontend-ui-mobile-ergonomics--brand-logo)
10. [Local Setup, Vercel Deployment & Testing](#10-local-setup-vercel-deployment--testing)

---

## 1. System Overview

**SV OncoPredict AI** is a zero-dependency, cross-platform full-stack oncology intelligence web application built with Python 3 (standard library) and vanilla HTML5/CSS3/ES6 JavaScript. It runs locally via Python (`server.py`) and deploys serverless on **Vercel** (`vercel.json` + `api/*.py`).

It unifies five interactive clinical and educational capabilities:

1. **AI Risk Predictor** — Multi-factor cancer risk stratification with a 7-axis radial risk radar chart, animated risk gauge, Explainable AI (XAI) divergence waterfall bars, carcinogen synergy alerts, personalized screening recommendations, and symptom/biomarker triage.
2. **Cancer Types & How They Come** — Searchable encyclopedia of 12 major cancers explaining cellular origins, 4-step pathogenesis progression, common causes, early/late warning symptoms, screening criteria, and precision biomarkers.
3. **Prevention & Simulator** — Evidence-based primary prevention pillars, routine screening schedule matrix, and an interactive counterfactual **"What-If" Prevention Simulator** that quantifies risk reductions from protective lifestyle changes.
4. **Treatment Suggestions** — Stage-stratified treatment pathway explorer (`Localized`, `Locally Advanced`, `Metastatic / Systemic`) per cancer type alongside explanations of core oncology modalities.
5. **AI Oncology Chat Assistant** — Context-aware interactive chat drawer (`Ask AI` / `AI Assistant`) supporting Google **Gemini (`gemini-2.5-flash`)** when `GEMINI_API_KEY` is configured, with a built-in knowledge-grounded Clinical Assistant fallback when no API key is present.

---

## 2. Architecture & Data Flow

The application supports two interchangeable runtime modes sharing identical Python business logic:
- **Local / Self-Hosted Mode:** `server.py` (`ThreadingHTTPServer`) serves static assets from `static/` and routes `/api/*` endpoints directly.
- **Vercel Serverless Mode:** `vercel.json` serves `static/` at `/` (`outputDirectory: "static"`) and deploys each Python handler in `api/*.py` as an independent serverless function.

```mermaid
flowchart LR
    U["Browser / Mobile UI (static/index.html + app.js)"] -->|"Local: server.py"| L["Local Python Server"]
    U -->|"Cloud: Vercel"| V["Vercel Static + api/*.py"]

    L --> ME["model_engine.py"]
    L --> KB["knowledge_base.py"]
    L --> PDF["report_pdf.py"]
    L --> AI["ai_assistant.py"]

    V --> ME
    V --> KB
    V --> PDF
    V --> AI

    AI -->|"When GEMINI_API_KEY set"| G["Gemini API (gemini-2.5-flash)"]
    AI -->|"No key / offline fallback"| KB
```

---

## 3. File-by-File Codebase Reference

| File | Purpose | Key Symbols / Components |
| :--- | :--- | :--- |
| `server.py` | Cross-platform local HTTP server & REST API | `OncoHandler`, `run_server` (`--host`, `--port`) |
| `model_engine.py` | 3-layer cancer risk prediction, triage & counterfactual engine | `predict_cancer_risk`, `apply_counterfactual_changes`, `simulate_prevention` |
| `knowledge_base.py` | Structured oncology dataset | `CANCER_TYPES`, `PREVENTION_PLAYBOOK`, `TREATMENT_MODALITIES` |
| `report_pdf.py` | Zero-dependency A4 PDF 1.4 report builder with SV logo badge | `build_detailed_pdf_report`, `_PDFCanvas` |
| `ai_assistant.py` | Context-aware Gemini & knowledge-grounded oncology chat engine | `generate_chat_response`, `_call_gemini`, `_knowledge_fallback_reply` |
| `vercel.json` | Vercel deployment config (`outputDirectory: "static"` + `includeFiles`) | Routes static root and bundles root Python modules into `api/*.py` |
| `api/_shared.py` | Shared Vercel Python handler base class | `VercelBaseHandler` |
| `api/health.py` | Vercel `GET /api/health` handler | `handler.do_GET` |
| `api/knowledge.py` | Vercel `GET /api/knowledge` handler | `handler.do_GET` |
| `api/predict.py` | Vercel `POST /api/predict` handler | `handler.do_POST` |
| `api/simulate.py` | Vercel `POST /api/simulate` handler | `handler.do_POST` |
| `api/export-pdf.py` | Vercel `POST /api/export-pdf` handler | `handler.do_POST` |
| `api/chat.py` | Vercel `POST /api/chat` handler | `handler.do_POST` |
| `static/favicon.svg` | Custom SV OncoPredict AI clinical shield-pulse logo & tab favicon | Vector SVG logo (`64x64`) |
| `static/index.html` | 4-view SPA, mobile bottom dock, AI chat drawer & SVG logo/favicon | `#view-predictor`, `#view-cancers`, `#view-prevention`, `#view-treatments`, `#aiChatDrawer` |
| `static/styles.css` | Design system, dark/light theme, radar/XAI bars, mobile & print CSS | `.mobile-bottom-nav`, `.chat-drawer`, `@media print` |
| `static/data.js` | Client-side synced oncology data & quick presets | `window.ONCO_DATA` (`low`, `smoker_radon`, `brca`, `triage`) |
| `static/app.js` | UI controller, SVG radar/gauge, API calls, chat drawer, fallback PDF | `runPrediction`, `renderRadarChart`, `initChatAssistant`, `exportReport`, `printModule` |
| `tests/test_model.py` | Automated unit, PDF, local HTTP & Vercel handler tests | `TestKnowledgeBase`, `TestModelEngine`, `TestHttpServer`, `TestVercelHandlers` |
| `run.bat` / `run.sh` | Windows and macOS/Linux launch scripts | Invokes `server.py` with optional CLI flags |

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
- **Explainable AI (XAI):** Returns `feature_attributions` sorted by absolute point impact, rendered in the UI with proportional divergence waterfall bars (`.xai-bar-fill.pos` / `.neg`).

---

## 5. AI Oncology Chat Assistant

`ai_assistant.py` powers the `POST /api/chat` endpoint and the responsive `#aiChatDrawer` interface:

- **Context-Aware Prompting:** Before answering, `_build_context_summary` computes the user's live risk profile (`overall_risk_index`, `risk_tier`, `relative_risk_multiplier`, `triage_level`, top 3 cancer pathways, top XAI drivers, synergy alerts, and active triage flags).
- **Gemini API Integration (`_call_gemini`):**
  - Reads `GEMINI_API_KEY` from server environment variables (`GEMINI_MODEL` defaults to `gemini-2.5-flash`).
  - Calls `https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent` via standard-library `urllib.request` with header `x-goog-api-key` (never exposing the API key to the browser).
- **Clinical Knowledge Fallback (`_knowledge_fallback_reply`):**
  - Automatically activates if `GEMINI_API_KEY` is unset or if the upstream API cannot be reached.
  - Matches questions about the user's score/drivers/screenings, any of the 12 cancer types, prevention actions, or treatment modalities directly from `knowledge_base.py` and `model_engine.py`.
- **Safe Client Rendering:** `formatChatMarkdown` in `static/app.js` HTML-escapes all response text first before rendering bold, italic, and bullet lists.

---

## 6. Oncology Knowledge Base

`knowledge_base.py` structures curated clinical education content across three datasets:

- **`CANCER_TYPES` (12 cancer profiles):** Lung (NSCLC & SCLC), Breast, Colorectal, Prostate, Skin (Melanoma & Non-Melanoma), Cervical, Liver (HCC), Stomach (Gastric), Pancreatic (PDAC), Leukemia (AML/CML/ALL/CLL), Lymphoma (Hodgkin & Non-Hodgkin), and Oral & Oropharyngeal. Each includes `id`, `name`, `category`, `system`, `summary`, a 4-step `how_it_comes` pathogenesis progression, `common_causes`, `symptoms`, `screening`, `biomarkers`, and `treatments` across `localized`, `locally_advanced`, and `metastatic` stages.
- **`PREVENTION_PLAYBOOK`:** 5 primary prevention pillars (Tobacco cessation, Metabolic health & exercise, High-fiber diet & alcohol limits, Vaccines & *H. pylori* eradication, UV & radon/PPE control) and a 7-row routine `screening_schedule`.
- **`TREATMENT_MODALITIES`:** 6 core modalities (`surgery`, `radiation`, `chemotherapy`, `immunotherapy`, `targeted`, `endocrine`).

---

## 7. REST API Specification

All endpoints work identically on local `server.py` (`http://127.0.0.1:8000`) and Vercel (`https://<your-app>.vercel.app`):

### `GET /api/health`
Returns service status (`{"status": "ok", "service": "SV OncoPredict AI"}`).

### `GET /api/knowledge`
Returns `cancer_types`, `prevention`, and `treatment_modalities`.

### `POST /api/predict`
Runs the 3-layer risk assessment on a patient profile JSON payload and returns `overall_risk_index`, `risk_tier`, `relative_risk_multiplier`, `triage_level`, `triage_summary`, `triage_flags`, `bmi`, `cancer_breakdown`, `feature_attributions`, `interaction_alerts`, `prevention_recommendations`, and `screening_checklist`.

### `POST /api/simulate`
Runs counterfactual "What-If" prevention simulation comparing baseline profile vs. toggled interventions (`quit_smoking`, `zero_alcohol`, `healthy_bmi`, `regular_exercise`, `high_fiber_diet`, `vaccinations`, `uv_protection`).

### `POST /api/export-pdf`
Generates and returns a downloadable multi-page A4 PDF (`Content-Type: application/pdf`, `Content-Disposition: attachment; filename="SV-OncoPredict-Detailed-Report-YYYY-MM-DD.pdf"`).

### `POST /api/chat`
Answers user questions using Gemini AI (`gemini-2.5-flash`) or the grounded Clinical Knowledge fallback.

**Request Body:**
```json
{
  "message": "Explain my current risk score",
  "history": [],
  "profile": { "age": 54, "sex": "male", "smoking_status": "current", "pack_years": 25 }
}
```

**Response Body:**
```json
{
  "reply": "...",
  "mode": "gemini | knowledge_fallback",
  "model": "gemini-2.5-flash | Clinical Knowledge Assistant",
  "suggestions": ["..."]
}
```

---

## 8. PDF Report Generator & Per-Module Printing

### Multi-Page PDF Export (`report_pdf.py`)
`build_detailed_pdf_report(profile, prediction)` constructs a valid PDF 1.4 binary stream using standard Type1 Helvetica/Helvetica-Bold fonts with an **SV** emblem header badge, automatic page breaks, and Latin-1 character normalization. Sections include Executive Risk Summary, Patient Profile, Synergy Alerts, Cancer-Specific Breakdown, XAI Attributions, Personalized Screening & Prevention Plan, and Pathogenesis + Stage-Stratified Treatment Suggestions for the top 3 focus cancers.

If offline without backend connectivity, `buildClientFallbackPdf` in `static/app.js` generates a valid single-page PDF locally in the browser.

### Per-Module Printing (`@media print` in `static/styles.css`)
Print output is strictly scoped to the **currently active module** (`.view-section:not(.active) { display: none !important; }`):
- **AI Risk Predictor (`Print Risk Module`):** Prints the complete clinical risk results, synergy alerts, cancer breakdown, XAI drivers, and screening/prevention plan.
- **Cancer Types (`Print Selected Cancer Guide`):** Prints only the selected cancer's detailed pathogenesis, causes, symptoms, screening, and biomarkers.
- **Prevention (`Print Prevention Plan`):** Prints the What-If comparison, 5 primary prevention pillars, and routine screening matrix.
- **Treatments (`Print Treatment Guide`):** Prints the selected cancer's stage-stratified treatment pathway and core modalities.

---

## 9. Frontend UI, Mobile Ergonomics & Brand Logo

- **Custom Brand Logo & Browser Tab Favicon:**
  - [static/favicon.svg](static/favicon.svg) provides the vector SV OncoPredict AI clinical shield-and-pulse logo, linked via `<link rel="icon" type="image/svg+xml" href="/favicon.svg" />` and `<link rel="apple-touch-icon" href="/favicon.svg" />` in `static/index.html` and mirrored inside `.brand-icon` in the navbar and the PDF title banner.
- **Data Visualizations:**
  - **Animated Risk Gauge (`#gaugeArc`, `#gaugeKnob`):** Semicircular risk indicator with `0 / 50 / 100` scale labels and dynamic tier-colored marker.
  - **7-Axis Radial Risk Radar (`renderRadarChart`):** Responsive inline SVG radar (`viewBox="0 0 380 264"`) with `Hide Radar` / `Show Radar` toggle.
  - **Step Progress Bar & Toast Feedback:** Live `Step 1 of 5` completion tracker and non-intrusive toast notifications (`#toastNotice`).
- **Mobile-First Layout (`<= 768px` / `<= 640px`):**
  - Fixed bottom app dock (`.mobile-bottom-nav`: `Predict`, `Cancers`, `Prevent`, `Treat`) with `env(safe-area-inset-bottom)` padding.
  - `minmax(0, 1fr)` grid tracks and `min-width: 0` children prevent horizontal overflow across small viewports.
  - Horizontal snap-scroll `.cancer-list` strip above the detail view on `<= 960px`, stacked card rows (`data-label`) for the Screening Matrix on `<= 640px`, `16px` mobile inputs to prevent iOS Safari auto-zoom, and responsive AI chat bottom sheet above the dock.

---

## 10. Local Setup, Vercel Deployment & Testing

### Running Locally (Windows, macOS, Linux)
- **Prerequisites:** Python 3.9+ (standard library only; no `pip install` needed).
- **Windows:** `run.bat` or `python server.py`
- **macOS / Linux:** `chmod +x run.sh && ./run.sh` or `python3 server.py`
- **Optional Gemini API Key (Local):**
  ```powershell
  $env:GEMINI_API_KEY = "your-gemini-api-key"
  python server.py
  ```
- **Custom Host / Port:** `python server.py --host 0.0.0.0 --port 8080`

### Deploying on Vercel
1. Connect the GitHub repository (`SV-OncoPredict-AI`) to Vercel with **Root Directory** left as `.` (empty).
2. `vercel.json` automatically serves `static/` at `/` and deploys `api/*.py` Python serverless functions.
3. *(Optional)* Add `GEMINI_API_KEY` under **Project Settings → Environment Variables** in Vercel and redeploy to enable `gemini-2.5-flash` responses in `/api/chat`.

### Running the Automated Test Suite
```bash
python -m unittest discover -s tests -v
```
`tests/test_model.py` runs **9 test suites** verifying knowledge base completeness, risk monotonicity, sex-specific filtering, symptom/biomarker triage, counterfactual simulation, multi-page PDF generation, local `server.py` endpoints, and all six Vercel `api/*.py` serverless handlers (`/api/health`, `/api/knowledge`, `/api/predict`, `/api/simulate`, `/api/export-pdf`, `/api/chat`).
