# SV OncoPredict AI — Cancer Risk Prediction, Prevention & Treatment System

A full-stack, zero-dependency clinical decision-support and oncology education web application featuring a modern responsive UI, an explainable multi-layer cancer risk prediction engine, a 12-cancer pathogenesis ("how it commonly comes") encyclopedia, a counterfactual "What-If" prevention simulator, stage-stratified treatment pathway guidance, and multi-page PDF clinical report export.

> **Medical Disclaimer:** This application is an educational and clinical decision-support simulation. It does **not** diagnose cancer or replace evaluation by a licensed physician or oncologist.

For full technical architecture, API schemas, model methodology, and user guides, see [DOCUMENTATION.md](DOCUMENTATION.md).

## Key Features

1. **AI Cancer Risk Predictor (`model_engine.py`)**
   - **3-Layer Hybrid Risk Engine:**
     1. *Epidemiological Log-Odds Baseline*: Age and biological sex incidence calibration across 10 major cancer pathways.
     2. *Non-Linear Carcinogen Interaction Tree*: Detects synergistic multipliers (Smoking × Asbestos, Smoking × Radon, Tobacco × Heavy Alcohol, Viral Hepatitis × Alcohol).
     3. *Bayesian Symptom & Biomarker Triage*: Updates diagnostic urgency for red-flag symptoms (hemoptysis, rectal bleeding, breast lump, ABCDE mole changes, jaundice, unexplained weight loss, abnormal bleeding, oral ulcer, dysphagia) and optional serum markers (`PSA`, `CEA`, `AFP`, `hs-CRP`).
   - **Explainable AI (XAI) Attribution:** Itemized breakdown with proportional divergence waterfall bars showing exact positive risk drivers and protective offsets.
   - **Interactive SVG Risk Gauge, 7-Axis Radial Risk Radar, Per-Module Print & Multi-Page PDF Export** (`report_pdf.py`).

2. **Cancer Types & How They Commonly Develop (`knowledge_base.py`)**
   - Covers **12 major cancers**: Lung (NSCLC & SCLC), Breast, Colorectal, Prostate, Skin (Melanoma & Non-Melanoma), Cervical, Liver (HCC), Stomach (Gastric), Pancreatic (PDAC), Leukemia (AML/CML/ALL/CLL), Lymphoma (Hodgkin & Non-Hodgkin), and Oral/Oropharyngeal.
   - Searchable and filterable explorer detailing **4-step pathogenesis**, common causes, warning symptoms, screening guidelines, and molecular biomarkers.

3. **Prevention Ways & Interactive "What-If" Simulator**
   - Toggle protective changes (smoking cessation, zero alcohol, healthy BMI, 180+ min/wk exercise, high-fiber diet, HPV & Hep B vaccination, UV protection) to quantify real-time risk score reductions.
   - Explains the 5 primary prevention pillars and provides a routine screening schedule matrix.

4. **Treatment Suggestions & Precision Oncology Explorer**
   - Stage-stratified treatment pathways (**Localized**, **Locally Advanced**, **Metastatic/Systemic**) for every cancer type, paired with key biomarker tests (`EGFR`, `HER2`, `BRCA1/2`, `MSI-H/dMMR`, `PD-L1`, `BRAF`, `BCR-ABL`).
   - Reference guide covering Surgery, Precision Radiation (IMRT/SBRT), Chemotherapy, Immunotherapy/CAR-T, Targeted Precision Medicine, and Hormone/Endocrine Therapy.

5. **AI Oncology Chat Assistant (`ai_assistant.py`, `/api/chat`)**
   - Context-aware chat drawer synced with your live risk profile, powered by **Gemini (`gemini-2.5-flash`)** when `GEMINI_API_KEY` is configured or a built-in knowledge-grounded Clinical Assistant fallback.

## Project Structure

- `server.py` — Cross-platform Python 3 HTTP server & REST API (`/api/health`, `/api/knowledge`, `/api/predict`, `/api/simulate`, `/api/export-pdf`, `/api/chat`).
- `vercel.json` & `api/` — Vercel static + Python serverless functions (`health.py`, `knowledge.py`, `predict.py`, `simulate.py`, `export-pdf.py`, `chat.py`).
- `model_engine.py` — Multi-layer cancer risk prediction, triage, and counterfactual simulation engine.
- `knowledge_base.py` — Structured oncology knowledge base.
- `ai_assistant.py` — Gemini API + clinical knowledge-grounded oncology chat engine.
- `report_pdf.py` — Zero-dependency multi-page PDF 1.4 clinical report generator.
- `static/` — Responsive mobile-first web UI (`index.html`, `styles.css`, `data.js`, `app.js`, `favicon.svg`) with Light/Dark mode, fixed mobile bottom dock, and per-module print stylesheets.
- `run.bat` / `run.sh` — Windows and macOS/Linux launch scripts.
- `tests/test_model.py` — Unit, PDF, HTTP server, and Vercel handler tests.
- `DOCUMENTATION.md` — Complete system & developer documentation.

## Running Locally (Windows, macOS, Linux)

- **Windows:** run `run.bat` or `python server.py`
- **macOS / Linux:** run `./run.sh` or `python3 server.py`
- **Custom host/port (e.g., LAN access):** `python server.py --host 0.0.0.0 --port 8000`

Then open **http://127.0.0.1:8000** in your browser.

## Running Tests

```bash
python -m unittest discover -s tests -v
```
