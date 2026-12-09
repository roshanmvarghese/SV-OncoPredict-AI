"""
SV OncoPredict AI - Multi-Model Cancer Risk Prediction & Clinical Triage Engine.

Architecture:
1. Calibrated Epidemiological Log-Odds Baseline (Age & Biological Sex curves).
2. Non-Linear Interaction Tree Layer (detecting synergistic carcinogen multipliers,
   e.g., Smoking x Asbestos, Smoking x Radon, Smoking x Alcohol, Viral Hepatitis x Alcohol).
3. Bayesian Symptom & Biomarker Triage Layer (updates diagnostic urgency when active
   red-flag symptoms or elevated serum markers are entered).
4. Explainable AI (XAI) Attribution Decomposition (waterfall breakdown of risk drivers
   and protective factors).
5. Counterfactual "What-If" Prevention Simulation helper.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

from knowledge_base import CANCER_TYPES


CANCER_MAP = {c["id"]: c for c in CANCER_TYPES}


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _compute_bmi(payload: Dict[str, Any]) -> float:
    if payload.get("bmi") is not None:
        try:
            return _clamp(float(payload["bmi"]), 13.0, 60.0)
        except (TypeError, ValueError):
            pass
    try:
        height_cm = float(payload.get("height_cm", 170))
        weight_kg = float(payload.get("weight_kg", 70))
        height_m = max(1.0, height_cm / 100.0)
        return _clamp(weight_kg / (height_m * height_m), 13.0, 60.0)
    except (TypeError, ValueError):
        return 24.0


def _tier_for_score(score: float) -> str:
    if score >= 68:
        return "High Priority"
    if score >= 45:
        return "Elevated"
    if score >= 24:
        return "Moderate"
    return "Low"


def _add_contrib(
    contribs: Dict[str, Dict[str, Any]],
    key: str,
    label: str,
    points: float,
    category: str,
    detail: str,
) -> None:
    if abs(points) < 0.1:
        return
    if key in contribs:
        contribs[key]["points"] = round(contribs[key]["points"] + points, 2)
    else:
        contribs[key] = {
            "key": key,
            "label": label,
            "points": round(points, 2),
            "category": category,
            "detail": detail,
        }


def predict_cancer_risk(raw_input: Dict[str, Any], _skip_optimizer: bool = False) -> Dict[str, Any]:
    """Run the multi-layer ensemble risk assessment on normalized patient profile."""
    age = int(_clamp(float(raw_input.get("age", 42)), 18, 95))
    sex = str(raw_input.get("sex", "female")).lower()
    if sex not in ("female", "male"):
        sex = "female"

    bmi = _compute_bmi(raw_input)
    smoking_status = str(raw_input.get("smoking_status", "never")).lower()
    pack_years = _clamp(float(raw_input.get("pack_years", 0) or 0), 0.0, 120.0)
    if smoking_status == "never":
        pack_years = 0.0

    alcohol_units = _clamp(float(raw_input.get("alcohol_units_week", 2) or 0), 0.0, 60.0)
    exercise_mins = _clamp(float(raw_input.get("exercise_minutes_week", 120) or 0), 0.0, 600.0)
    diet_quality = str(raw_input.get("diet_quality", "moderate")).lower()  # poor, moderate, high_fiber
    processed_meat = str(raw_input.get("processed_meat_freq", "occasional")).lower()  # rare, occasional, daily
    sun_exposure = str(raw_input.get("sun_exposure", "moderate")).lower()  # low, moderate, high
    sunburns = int(_clamp(float(raw_input.get("sunburns_history", 1) or 0), 0, 20))
    fair_skin = bool(raw_input.get("fair_skin", False))

    occupational = set(raw_input.get("occupational_hazards", []) or [])
    family_history = set(raw_input.get("family_history", []) or [])
    genetics = set(raw_input.get("genetic_mutations", []) or [])
    infections = set(raw_input.get("infections", []) or [])
    vaccinations = set(raw_input.get("vaccinations", []) or [])
    symptoms = set(raw_input.get("symptoms", []) or [])
    biomarkers = raw_input.get("biomarkers", {}) or {}
    screenings = set(raw_input.get("up_to_date_screenings", []) or [])

    # Individual cancer risk log-odds accumulators (baseline priors)
    cancer_logits: Dict[str, float] = {
        "lung": -3.1,
        "breast": -2.4 if sex == "female" else -6.0,
        "colorectal": -2.7,
        "prostate": -2.6 if sex == "male" else -9.0,
        "melanoma": -2.9,
        "cervical": -3.2 if sex == "female" else -9.0,
        "liver": -3.6,
        "stomach": -3.5,
        "pancreatic": -3.7,
        "oral": -3.5,
    }
    cancer_drivers: Dict[str, List[str]] = {k: [] for k in cancer_logits}
    contribs: Dict[str, Dict[str, Any]] = {}
    interaction_alerts: List[Dict[str, str]] = []

    # 1. Age Curve (Epidemiological incidence climbs nonlinearly after 40)
    age_delta = max(0.0, (age - 30) / 15.0)
    age_pts = round(min(22.0, (age_delta ** 1.35) * 4.2), 2)
    if age_pts > 0.5:
        _add_contrib(
            contribs,
            "age",
            f"Age ({age} yrs)",
            age_pts,
            "Demographics",
            "Somatic DNA mutations accumulate steadily with chronological age.",
        )
    for cid in cancer_logits:
        if cid == "cervical":
            # Cervical peaks 35-55
            cancer_logits[cid] += 0.35 if 30 <= age <= 60 else 0.1
        elif cid == "prostate" and sex == "male":
            cancer_logits[cid] += max(0.0, (age - 45) / 14.0) * 0.85
        else:
            cancer_logits[cid] += age_delta * 0.45

    # 2. Tobacco & Pack-Year Hazard
    tobacco_pts = 0.0
    if smoking_status == "current":
        tobacco_pts = 11.0 + min(19.0, pack_years * 0.55)
        lung_add = 1.45 + min(1.8, pack_years * 0.048)
        cancer_logits["lung"] += lung_add
        cancer_logits["oral"] += 0.9 + min(0.9, pack_years * 0.025)
        cancer_logits["pancreatic"] += 0.75 + min(0.6, pack_years * 0.015)
        cancer_logits["stomach"] += 0.45
        cancer_logits["colorectal"] += 0.35
        cancer_logits["cervical"] += 0.40 if sex == "female" else 0.0
        cancer_drivers["lung"].append("Active tobacco smoking")
        cancer_drivers["oral"].append("Tobacco carcinogen field exposure")
        cancer_drivers["pancreatic"].append("Current smoking")
        _add_contrib(
            contribs,
            "smoking",
            f"Current Smoker ({pack_years:.0f} pack-yrs)",
            tobacco_pts,
            "Lifestyle",
            "Tobacco smoke delivers 70+ systemic carcinogens affecting lung, pancreas, oral cavity, and GI tract.",
        )
    elif smoking_status == "former":
        tobacco_pts = 4.0 + min(11.0, pack_years * 0.32)
        cancer_logits["lung"] += 0.75 + min(1.1, pack_years * 0.028)
        cancer_logits["oral"] += 0.4
        cancer_logits["pancreatic"] += 0.35
        cancer_drivers["lung"].append("Former smoking history")
        _add_contrib(
            contribs,
            "smoking",
            f"Former Smoker ({pack_years:.0f} pack-yrs)",
            tobacco_pts,
            "Lifestyle",
            "Residual DNA adduct burden declines progressively over 10-15 smoke-free years.",
        )
    elif smoking_status == "secondhand":
        tobacco_pts = 4.5
        cancer_logits["lung"] += 0.45
        cancer_drivers["lung"].append("Secondhand smoke exposure")
        _add_contrib(
            contribs,
            "smoking",
            "Secondhand Smoke Exposure",
            tobacco_pts,
            "Environment",
            "Chronic passive inhalation increases non-smoker lung cancer risk by ~20-30%.",
        )

    # 3. Alcohol Intake
    if alcohol_units >= 14:
        alc_pts = 6.5 + min(7.5, (alcohol_units - 14) * 0.25)
        cancer_logits["liver"] += 0.95
        cancer_logits["oral"] += 0.85
        cancer_logits["colorectal"] += 0.45
        if sex == "female":
            cancer_logits["breast"] += 0.55
            cancer_drivers["breast"].append("Heavy alcohol intake")
        cancer_drivers["liver"].append("High alcohol intake")
        cancer_drivers["oral"].append("Heavy alcohol use")
        _add_contrib(
            contribs,
            "alcohol",
            f"Heavy Alcohol ({alcohol_units:.0f} units/wk)",
            alc_pts,
            "Lifestyle",
            "Ethanol metabolizes into DNA-crosslinking acetaldehyde and elevates circulating estrogen.",
        )
    elif alcohol_units >= 5:
        alc_pts = 2.8
        cancer_logits["colorectal"] += 0.2
        if sex == "female":
            cancer_logits["breast"] += 0.25
        _add_contrib(
            contribs,
            "alcohol",
            f"Moderate Alcohol ({alcohol_units:.0f} units/wk)",
            alc_pts,
            "Lifestyle",
            "Even moderate alcohol modestly raises breast and colorectal cancer risk.",
        )
    elif alcohol_units == 0:
        _add_contrib(
            contribs,
            "alcohol_zero",
            "Alcohol-Free Lifestyle",
            -2.5,
            "Protective",
            "Eliminates acetaldehyde-mediated mucosal and hepatic DNA damage.",
        )

    # 4. BMI & Metabolic Health
    if bmi >= 30:
        bmi_pts = 7.5 + min(5.5, (bmi - 30) * 0.45)
        cancer_logits["colorectal"] += 0.65
        cancer_logits["liver"] += 0.75
        cancer_logits["pancreatic"] += 0.55
        if sex == "female":
            cancer_logits["breast"] += 0.55 if age >= 50 else 0.2
            cancer_drivers["breast"].append("Elevated BMI / aromatase estrogen")
        cancer_drivers["colorectal"].append("Obesity / insulin-IGF-1 signaling")
        cancer_drivers["liver"].append("Metabolic fatty liver risk (BMI >=30)")
        _add_contrib(
            contribs,
            "bmi",
            f"Obesity (BMI {bmi:.1f})",
            bmi_pts,
            "Metabolic",
            "Visceral adiposity drives chronic inflammation, hyperinsulinemia, and peripheral estrogen synthesis.",
        )
    elif bmi >= 25:
        _add_contrib(
            contribs,
            "bmi",
            f"Overweight (BMI {bmi:.1f})",
            3.0,
            "Metabolic",
            "Mild elevation in metabolic insulin/IGF-1 signaling.",
        )
        cancer_logits["colorectal"] += 0.25
        cancer_logits["liver"] += 0.25

    # 5. Physical Activity
    if exercise_mins >= 150:
        ex_pts = -5.5 if exercise_mins >= 240 else -4.0
        cancer_logits["colorectal"] -= 0.45
        if sex == "female":
            cancer_logits["breast"] -= 0.35
        _add_contrib(
            contribs,
            "exercise",
            f"Regular Physical Activity ({exercise_mins:.0f} min/wk)",
            ex_pts,
            "Protective",
            "Lowers systemic insulin, improves immune NK-cell surveillance, and speeds colonic transit.",
        )
    elif exercise_mins < 45:
        _add_contrib(
            contribs,
            "sedentary",
            "Sedentary Lifestyle (<45 min/wk)",
            4.2,
            "Lifestyle",
            "Physical inactivity impairs insulin sensitivity and immune surveillance.",
        )
        cancer_logits["colorectal"] += 0.35

    # 6. Diet & Processed Meats
    if diet_quality == "high_fiber":
        cancer_logits["colorectal"] -= 0.4
        cancer_logits["stomach"] -= 0.25
        _add_contrib(
            contribs,
            "diet",
            "High-Fiber Plant-Forward Diet",
            -4.2,
            "Protective",
            "Dietary fiber produces anti-carcinogenic butyrate and phytonutrients neutralize free radicals.",
        )
    elif diet_quality == "poor":
        cancer_logits["colorectal"] += 0.45
        cancer_logits["stomach"] += 0.45
        cancer_drivers["colorectal"].append("Low-fiber diet")
        _add_contrib(
            contribs,
            "diet",
            "Low-Fiber / High-Salt Ultra-Processed Diet",
            4.8,
            "Lifestyle",
            "Low fiber slows mucosal clearance; high salt/nitrates irritate gastric epithelium.",
        )

    if processed_meat == "daily":
        cancer_logits["colorectal"] += 0.55
        cancer_logits["stomach"] += 0.35
        cancer_drivers["colorectal"].append("Daily processed/red meat intake")
        _add_contrib(
            contribs,
            "processed_meat",
            "Daily Processed/Red Meat",
            4.2,
            "Lifestyle",
            "Heme iron and N-nitroso preservatives classified as IARC Group 1 colorectal carcinogens.",
        )

    # 7. UV & Skin Factors
    uv_pts = 0.0
    if sun_exposure == "high":
        uv_pts += 4.2
        cancer_logits["melanoma"] += 0.85
        cancer_drivers["melanoma"].append("High cumulative UV exposure")
    if sunburns >= 3:
        uv_pts += 4.5
        cancer_logits["melanoma"] += 0.9
        cancer_drivers["melanoma"].append(f"{sunburns}+ blistering sunburns")
    if fair_skin:
        uv_pts += 2.0
        cancer_logits["melanoma"] += 0.55
        cancer_drivers["melanoma"].append("UV-sensitive fair phenotype")
    if uv_pts > 0:
        _add_contrib(
            contribs,
            "uv",
            "Cumulative UV & Sunburn Exposure",
            uv_pts,
            "Environment",
            "UVB/UVA photons induce cyclobutane pyrimidine dimers and BRAF/NRAS driver mutations.",
        )

    # 8. Occupational & Environmental Carcinogens
    if "asbestos" in occupational:
        cancer_logits["lung"] += 1.05
        cancer_drivers["lung"].append("Asbestos exposure")
        _add_contrib(
            contribs,
            "asbestos",
            "Occupational Asbestos Exposure",
            7.5,
            "Environment",
            "Asbestos fibers lodge in pleura/bronchi causing chronic oxidative DNA damage.",
        )
    if "radon" in occupational:
        cancer_logits["lung"] += 0.95
        cancer_drivers["lung"].append("Indoor/occupational Radon")
        _add_contrib(
            contribs,
            "radon",
            "Elevated Radon Gas Exposure",
            6.5,
            "Environment",
            "Alpha-particle decay from radon damages bronchial epithelial chromosomes.",
        )
    if "benzene" in occupational or "radiation" in occupational:
        _add_contrib(
            contribs,
            "benzene_rad",
            "Benzene / Ionizing Radiation Exposure",
            6.2,
            "Environment",
            "Known clastogenic triggers for hematologic malignancies and solid tumors.",
        )
        cancer_logits["lung"] += 0.35
    if "air_pollution" in occupational:
        cancer_logits["lung"] += 0.45
        _add_contrib(
            contribs,
            "pm25",
            "Heavy Urban / Industrial PM2.5 Exposure",
            3.5,
            "Environment",
            "Fine particulates promote EGFR-mutant lung tumor promotion via macrophage IL-1beta.",
        )

    # 9. Infections & Vaccinations
    if "hpv" in infections:
        if sex == "female":
            cancer_logits["cervical"] += 1.85
            cancer_drivers["cervical"].append("Persistent High-Risk HPV")
        cancer_logits["oral"] += 1.05
        cancer_drivers["oral"].append("High-risk HPV infection")
        _add_contrib(
            contribs,
            "hpv",
            "High-Risk HPV Infection",
            8.5,
            "Infectious",
            "HPV E6/E7 oncoproteins inactivate p53 and Rb tumor suppressors.",
        )
    if "hpv_vaccine" in vaccinations:
        if sex == "female":
            cancer_logits["cervical"] -= 1.35
        cancer_logits["oral"] -= 0.7
        _add_contrib(
            contribs,
            "hpv_vax",
            "HPV Vaccination Completed",
            -4.5,
            "Protective",
            "Neutralizes oncogenic HPV-16/18/31/33/45/52/58 strains prior to epithelial integration.",
        )

    if "hbv_hcv" in infections:
        cancer_logits["liver"] += 2.1
        cancer_drivers["liver"].append("Chronic Hepatitis B/C infection")
        _add_contrib(
            contribs,
            "hepatitis",
            "Chronic Hepatitis B or C",
            9.5,
            "Infectious",
            "Drives persistent hepatocyte necro-inflammation, cirrhosis, and HBV DNA integration.",
        )
    if "hbv_vaccine" in vaccinations:
        cancer_logits["liver"] -= 0.75
        _add_contrib(
            contribs,
            "hbv_vax",
            "Hepatitis B Immunity",
            -2.8,
            "Protective",
            "Prevents chronic HBV carrier state and hepatocellular carcinoma.",
        )

    if "h_pylori" in infections:
        cancer_logits["stomach"] += 1.55
        cancer_drivers["stomach"].append("Helicobacter pylori infection")
        _add_contrib(
            contribs,
            "h_pylori",
            "Chronic H. pylori Gastritis",
            6.2,
            "Infectious",
            "Initiates Correa cascade from chronic gastritis to intestinal metaplasia and gastric cancer.",
        )

    # 10. Family History & Hereditary Genetics
    fam_map = {
        "breast": ("Breast/Ovarian Family History", 0.95, 6.5),
        "colorectal": ("Colorectal Family History", 0.95, 6.5),
        "lung": ("Lung Cancer Family History", 0.7, 4.8),
        "prostate": ("Prostate Cancer Family History", 0.9, 5.5),
        "melanoma": ("Melanoma Family History", 0.85, 5.2),
        "pancreatic": ("Pancreatic Cancer Family History", 1.15, 6.5),
    }
    for fkey, (flabel, flogit, fpts) in fam_map.items():
        if fkey in family_history:
            if fkey == "prostate" and sex != "male":
                continue
            cancer_logits[fkey] += flogit
            cancer_drivers[fkey].append("First-degree family history")
            _add_contrib(contribs, f"fam_{fkey}", flabel, fpts, "Genetics", "Shared hereditary variants and familial risk clustering.")

    if "brca" in genetics:
        if sex == "female":
            cancer_logits["breast"] += 1.95
            cancer_drivers["breast"].append("BRCA1/2 pathogenic variant")
        else:
            cancer_logits["prostate"] += 1.25
            cancer_drivers["prostate"].append("BRCA2 homologous repair variant")
        cancer_logits["pancreatic"] += 1.05
        cancer_drivers["pancreatic"].append("BRCA1/2 variant")
        _add_contrib(
            contribs,
            "brca",
            "BRCA1/2 Germline Mutation",
            14.5,
            "Genetics",
            "Impaired homologous recombination DNA repair substantially increases breast, ovarian, prostate, and pancreatic risk.",
        )
    if "lynch" in genetics:
        cancer_logits["colorectal"] += 2.05
        cancer_logits["stomach"] += 1.05
        cancer_logits["pancreatic"] += 0.8
        cancer_drivers["colorectal"].append("Lynch Syndrome (MMR defect)")
        _add_contrib(
            contribs,
            "lynch",
            "Lynch Syndrome (MLH1/MSH2/MSH6)",
            14.0,
            "Genetics",
            "Mismatch repair deficiency accelerates microsatellite instability (MSI-H) tumorigenesis.",
        )
    if "tp53" in genetics:
        for cid in ("breast", "colorectal", "lung", "pancreatic", "melanoma"):
            cancer_logits[cid] += 1.15
        _add_contrib(
            contribs,
            "tp53",
            "Li-Fraumeni (TP53) Syndrome",
            16.0,
            "Genetics",
            "Loss of guardian-of-the-genome TP53 pathway predisposes to multi-organ early malignancies.",
        )

    # 11. Non-Linear Interaction Tree Layer (Synergies)
    if smoking_status in ("current", "former") and "asbestos" in occupational:
        cancer_logits["lung"] += 1.1
        _add_contrib(
            contribs,
            "syn_smoke_asbestos",
            "Synergy: Tobacco × Asbestos",
            8.0,
            "Interaction",
            "Multiplicative carcinogenesis increases lung risk far beyond additive effects.",
        )
        interaction_alerts.append({
            "title": "Multiplicative Synergy: Smoking + Asbestos",
            "severity": "critical",
            "detail": "Combined tobacco and asbestos exposure multiplies lung cancer risk dramatically due to impaired mucociliary clearance and chronic free-radical injury.",
        })

    if smoking_status in ("current", "former") and "radon" in occupational:
        cancer_logits["lung"] += 0.85
        _add_contrib(
            contribs,
            "syn_smoke_radon",
            "Synergy: Tobacco × Radon",
            6.5,
            "Interaction",
            "Radon progeny attach to smoke particulates and lodge deeply in bronchial bifurcations.",
        )
        interaction_alerts.append({
            "title": "High-Risk Synergy: Smoking + Radon",
            "severity": "high",
            "detail": "Radon exposure in smokers amplifies alpha-radiation injury to bronchial epithelium. Home radon mitigation and smoking cessation cut this synergy sharply.",
        })

    if smoking_status == "current" and alcohol_units >= 14:
        cancer_logits["oral"] += 0.95
        _add_contrib(
            contribs,
            "syn_smoke_alc",
            "Synergy: Tobacco × Heavy Alcohol",
            5.5,
            "Interaction",
            "Alcohol acts as a solvent enhancing mucosal penetration of tobacco nitrosamines.",
        )
        interaction_alerts.append({
            "title": "Mucosal Synergy: Tobacco + Heavy Alcohol",
            "severity": "high",
            "detail": "Alcohol increases oral/esophageal mucosal permeability to tobacco carcinogens, multiplying head & neck cancer risk.",
        })

    if "hbv_hcv" in infections and alcohol_units >= 10:
        cancer_logits["liver"] += 0.85
        interaction_alerts.append({
            "title": "Hepatic Synergy: Viral Hepatitis + Alcohol",
            "severity": "high",
            "detail": "Concurrent viral hepatitis and alcohol rapidly accelerates cirrhosis and hepatocellular carcinoma progression.",
        })

    # 12. Screening Protective Offset
    if len(screenings) > 0:
        scr_pts = -min(6.0, len(screenings) * 2.0)
        _add_contrib(
            contribs,
            "screening_up_to_date",
            f"Up-to-Date Preventive Screenings ({len(screenings)})",
            scr_pts,
            "Protective",
            "Routine screening catches precancerous lesions (polyps, CIN, DCIS) before invasive progression.",
        )

    # 13. Bayesian Symptom & Biomarker Triage Layer
    triage_flags: List[str] = []
    symptom_rules = {
        "hemoptysis": ("Coughing up blood / persistent >3wk cough", "lung", 1.35, 11.0),
        "weight_loss": ("Unexplained >5% weight loss", "pancreatic", 0.9, 8.5),
        "breast_lump": ("New breast/axillary lump or skin dimpling", "breast", 1.5, 11.5),
        "rectal_bleeding": ("Rectal bleeding / persistent bowel change", "colorectal", 1.4, 11.0),
        "mole_change": ("Changing/bleeding ABCDE skin lesion", "melanoma", 1.45, 9.5),
        "abnormal_bleeding": ("Unexplained post-coital / post-menopausal bleeding", "cervical", 1.35, 9.5),
        "jaundice": ("Painless jaundice / dark urine", "pancreatic", 1.5, 12.0),
        "oral_ulcer": ("Non-healing oral ulcer (>3 weeks) or neck lump", "oral", 1.35, 9.5),
        "dysphagia": ("Progressive difficulty swallowing / early satiety", "stomach", 1.15, 8.5),
    }

    for sym_key, (sym_label, target_cid, logit_boost, pts) in symptom_rules.items():
        if sym_key in symptoms:
            if target_cid in ("breast", "cervical") and sex != "female" and target_cid == "cervical":
                continue
            cancer_logits[target_cid] += logit_boost
            cancer_drivers[target_cid].append(f"Active red-flag symptom: {sym_label}")
            triage_flags.append(sym_label)
            _add_contrib(
                contribs,
                f"sym_{sym_key}",
                f"Symptom: {sym_label}",
                pts,
                "Clinical Triage",
                "Active red-flag clinical symptom warrants prompt diagnostic evaluation (imaging/biopsy).",
            )

    # Optional Biomarkers
    psa_val = biomarkers.get("psa")
    if sex == "male" and psa_val not in (None, ""):
        try:
            psa = float(psa_val)
            if psa >= 4.0:
                boost = 1.25 if psa < 10 else 1.95
                cancer_logits["prostate"] += boost
                cancer_drivers["prostate"].append(f"Elevated PSA ({psa:.1f} ng/mL)")
                triage_flags.append(f"Elevated PSA ({psa:.1f} ng/mL)")
                _add_contrib(contribs, "bio_psa", f"Elevated PSA ({psa:.1f} ng/mL)", 10.0, "Biomarker", "PSA >=4.0 ng/mL warrants urology multiparametric MRI review.")
        except (TypeError, ValueError):
            pass

    cea_val = biomarkers.get("cea")
    if cea_val not in (None, ""):
        try:
            cea = float(cea_val)
            if cea > 5.0:
                cancer_logits["colorectal"] += 1.0
                cancer_logits["pancreatic"] += 0.65
                triage_flags.append(f"Elevated CEA ({cea:.1f} ng/mL)")
                _add_contrib(contribs, "bio_cea", f"Elevated CEA ({cea:.1f} ng/mL)", 8.0, "Biomarker", "Elevated carcinoembryonic antigen requires GI/imaging correlation.")
        except (TypeError, ValueError):
            pass

    afp_val = biomarkers.get("afp")
    if afp_val not in (None, ""):
        try:
            afp = float(afp_val)
            if afp > 20.0:
                cancer_logits["liver"] += 1.45
                cancer_drivers["liver"].append(f"Elevated AFP ({afp:.1f} ng/mL)")
                triage_flags.append(f"Elevated AFP ({afp:.1f} ng/mL)")
                _add_contrib(contribs, "bio_afp", f"Elevated AFP ({afp:.1f} ng/mL)", 9.0, "Biomarker", "Elevated Alpha-Fetoprotein requires multiphasic liver MRI/CT.")
        except (TypeError, ValueError):
            pass

    crp_val = biomarkers.get("crp")
    if crp_val not in (None, ""):
        try:
            crp = float(crp_val)
            if crp > 10.0:
                _add_contrib(contribs, "bio_crp", f"Elevated hs-CRP ({crp:.1f} mg/L)", 3.5, "Biomarker", "Reflects systemic inflammatory tone associated with elevated tumor microenvironment risk.")
        except (TypeError, ValueError):
            pass

    # Aggregate Overall Score (calibrated clinical & XAI-consistent score)
    base_score = 12.0
    total_points = sum(c["points"] for c in contribs.values())
    overall_score = round(_clamp(base_score + total_points, 4.0, 96.0), 1)
    overall_tier = _tier_for_score(overall_score)
    relative_risk = round(_clamp(0.45 + (overall_score / 28.0) ** 1.25, 0.4, 8.5), 2)

    # Convert Cancer Logits -> Calibrated Cancer-Specific Scores (0-100)
    cancer_breakdown: List[Dict[str, Any]] = []
    for cid, logit in cancer_logits.items():
        if sex == "male" and cid == "cervical":
            continue
        if sex == "female" and cid == "prostate":
            continue
        prob_scaled = round(_clamp(_sigmoid(logit) * 100.0, 2.0, 95.0), 1)
        cmeta = CANCER_MAP[cid]
        cancer_breakdown.append({
            "id": cid,
            "name": cmeta["name"],
            "score": prob_scaled,
            "tier": _tier_for_score(prob_scaled),
            "drivers": cancer_drivers[cid][:3] if cancer_drivers[cid] else ["Age/baseline population risk"],
            "screening": cmeta["screening"],
            "biomarkers": cmeta["biomarkers"],
        })

    cancer_breakdown.sort(key=lambda x: x["score"], reverse=True)

    # Sort XAI attributions (largest positive & negative magnitudes first)
    xai_list = sorted(contribs.values(), key=lambda x: abs(x["points"]), reverse=True)

    # Determine Clinical Triage Urgency
    if len(triage_flags) >= 2 or (len(triage_flags) == 1 and overall_score >= 55):
        triage_level = "Prompt Diagnostic Evaluation Recommended"
        triage_summary = (
            "Active red-flag symptoms or abnormal biomarkers were reported. Schedule a physician "
            "appointment promptly for targeted diagnostic imaging, endoscopy, or tissue evaluation."
        )
    elif len(triage_flags) == 1:
        triage_level = "Timely Clinical Assessment Advised"
        triage_summary = (
            "One symptom or biomarker flag was noted. Discuss targeted diagnostic workup with your doctor soon."
        )
    elif overall_score >= 50:
        triage_level = "Enhanced Preventive Screening & Risk Reduction"
        triage_summary = (
            "No active red-flag symptoms, but cumulative lifestyle/genetic/environmental risk is elevated. "
            "Prioritize recommended screenings and modifiable risk reduction."
        )
    else:
        triage_level = "Routine Prevention & Age-Appropriate Screening"
        triage_summary = (
            "Risk profile is low to moderate. Maintain healthy habits, vaccinations, and routine screening intervals."
        )

    # Personalized Prevention Recommendations + Quantified Impact
    recommendations: List[Dict[str, Any]] = []
    if smoking_status == "current":
        recommendations.append({
            "title": "Enroll in Structured Smoking Cessation",
            "impact_pts": round(min(22.0, tobacco_pts * 0.72), 1),
            "detail": "Stopping tobacco slashes lung, pancreatic, and oral cancer trajectories—cutting excess lung cancer risk in half within 10 years.",
        })
    if alcohol_units >= 5:
        recommendations.append({
            "title": "Reduce Alcohol to <=2 Units/Week (or Zero)",
            "impact_pts": round(min(10.0, alcohol_units * 0.35), 1),
            "detail": "Reduces acetaldehyde DNA damage and lowers breast, liver, colorectal, and oral cancer risk.",
        })
    if bmi >= 25:
        recommendations.append({
            "title": "Gradual Metabolic Weight Optimization (Target BMI 18.5-24.9)",
            "impact_pts": round(min(9.0, (bmi - 23.5) * 0.65), 1),
            "detail": "Reduces hyperinsulinemia, visceral inflammation, and peripheral estrogen conversion.",
        })
    if exercise_mins < 150:
        recommendations.append({
            "title": "Reach 150-300 Min/Week Moderate Exercise",
            "impact_pts": 5.5,
            "detail": "Improves immune surveillance and reduces colorectal and breast cancer incidence by 15-25%.",
        })
    if diet_quality != "high_fiber" or processed_meat == "daily":
        recommendations.append({
            "title": "Shift to >=30g/day Fiber & Cut Processed Meats",
            "impact_pts": 5.0,
            "detail": "Boosts protective colonic butyrate and eliminates nitrosamine/heme-iron mucosal stress.",
        })
    if "hpv_vaccine" not in vaccinations and age <= 45:
        recommendations.append({
            "title": "Discuss HPV Vaccination with Your Clinician",
            "impact_pts": 4.2,
            "detail": "Prevents >90% of high-risk HPV-driven cervical and oropharyngeal cancers.",
        })
    if "hbv_vaccine" not in vaccinations:
        recommendations.append({
            "title": "Verify Hepatitis B Immunity / Vaccination",
            "impact_pts": 2.8,
            "detail": "World's first anti-cancer vaccine—protects against chronic HBV and liver cancer.",
        })
    if sun_exposure == "high" or sunburns >= 2:
        recommendations.append({
            "title": "Daily SPF 30+ Photoprotection & Annual Skin Check",
            "impact_pts": 4.5,
            "detail": "Prevents additional UV pyrimidine dimer mutations and detects early thin melanomas.",
        })
    if "radon" in occupational or not recommendations:
        recommendations.append({
            "title": "Home Radon Testing & Preventive Screening Adherence",
            "impact_pts": 3.5,
            "detail": "Ensure indoor radon <4 pCi/L and stay current with age-based colonoscopy, mammography, or LDCT.",
        })

    # Personalized Screening Checklist
    applicable_screenings: List[Dict[str, str]] = []
    if sex == "female" and 21 <= age <= 65:
        applicable_screenings.append({
            "cancer": "Cervical Cancer",
            "action": "Primary HPV test every 5 years (or Pap every 3 years)",
            "priority": "High" if "hpv" in infections else "Standard",
        })
    if sex == "female" and (age >= 40 or "breast" in family_history or "brca" in genetics):
        applicable_screenings.append({
            "cancer": "Breast Cancer",
            "action": "Annual/biennial Mammogram" + (" + Breast MRI (high genetic/family risk)" if ("brca" in genetics or "breast" in family_history) else ""),
            "priority": "High" if ("brca" in genetics or "breast" in family_history) else "Standard",
        })
    if age >= 45 or "colorectal" in family_history or "lynch" in genetics:
        applicable_screenings.append({
            "cancer": "Colorectal Cancer",
            "action": "Colonoscopy every 10 yrs (or every 1-2 yrs if Lynch syndrome) / Annual FIT",
            "priority": "High" if ("lynch" in genetics or "colorectal" in family_history) else "Standard",
        })
    if (50 <= age <= 80 and pack_years >= 20) or ("asbestos" in occupational and smoking_status != "never"):
        applicable_screenings.append({
            "cancer": "Lung Cancer",
            "action": "Annual Low-Dose Chest CT (LDCT)",
            "priority": "High",
        })
    if sex == "male" and (age >= 50 or ((age >= 40) and ("prostate" in family_history or "brca" in genetics))):
        applicable_screenings.append({
            "cancer": "Prostate Cancer",
            "action": "Discuss baseline PSA blood test (+/- multiparametric MRI if elevated)",
            "priority": "High" if ("prostate" in family_history or "brca" in genetics) else "Standard",
        })
    if "hbv_hcv" in infections:
        applicable_screenings.append({
            "cancer": "Liver Cancer (HCC)",
            "action": "Abdominal Ultrasound + AFP blood test every 6 months",
            "priority": "High",
        })
    if sunburns >= 3 or fair_skin or "melanoma" in family_history:
        applicable_screenings.append({
            "cancer": "Melanoma / Skin",
            "action": "Annual full-body dermatologic skin exam + monthly ABCDE self-check",
            "priority": "Elevated",
        })

    optimal_path = [] if _skip_optimizer else find_optimal_interventions(raw_input, overall_score)

    return {
        "overall_risk_index": overall_score,
        "risk_tier": overall_tier,
        "relative_risk_multiplier": relative_risk,
        "triage_level": triage_level,
        "triage_summary": triage_summary,
        "triage_flags": triage_flags,
        "bmi": round(bmi, 1),
        "cancer_breakdown": cancer_breakdown,
        "feature_attributions": xai_list,
        "interaction_alerts": interaction_alerts,
        "prevention_recommendations": recommendations[:6],
        "screening_checklist": applicable_screenings,
        "optimal_action_path": optimal_path,
        "model_metadata": {
            "service": "SV OncoPredict AI",
            "layers": [
                "Epidemiological Log-Odds Baseline (Age/Sex)",
                "Non-Linear Carcinogen Interaction Tree",
                "Bayesian Symptom & Biomarker Triage",
                "Greedy Counterfactual Risk Optimizer",
            ],
        },
    }


_OPTIMIZER_ACTIONS = [
    ("quit_smoking", "Eliminate Tobacco / Smoke Exposure"),
    ("zero_alcohol", "Eliminate Alcohol Intake"),
    ("healthy_bmi", "Optimize BMI (<25 kg/m²)"),
    ("regular_exercise", "Reach 180+ Min/Wk Exercise"),
    ("high_fiber_diet", "High-Fiber Diet & Cut Processed Meat"),
    ("vaccinations", "Complete HPV & Hep B Vaccines"),
    ("uv_protection", "Strict Daily SPF & UV Protection"),
]


def find_optimal_interventions(
    base_profile: Dict[str, Any], current_score: float, max_steps: int = 3
) -> List[Dict[str, Any]]:
    """Greedy counterfactual optimizer finding highest-ROI risk-reducing actions."""
    working = dict(base_profile)
    running_score = current_score
    remaining = list(_OPTIMIZER_ACTIONS)
    chosen: List[Dict[str, Any]] = []

    for _ in range(max_steps):
        best_key = ""
        best_label = ""
        best_new_score = running_score
        best_profile = working

        for key, label in remaining:
            candidate = apply_counterfactual_changes(working, {key: True})
            cand_score = predict_cancer_risk(candidate, _skip_optimizer=True)["overall_risk_index"]
            if cand_score < best_new_score - 0.15:
                best_new_score = cand_score
                best_key = key
                best_label = label
                best_profile = candidate

        if not best_key:
            break

        delta = round(running_score - best_new_score, 1)
        chosen.append({
            "key": best_key,
            "label": best_label,
            "delta_pts": delta,
            "projected_score": best_new_score,
        })
        running_score = best_new_score
        working = best_profile
        remaining = [(k, l) for k, l in remaining if k != best_key]

    return chosen


def apply_counterfactual_changes(
    base_profile: Dict[str, Any], modifications: Dict[str, Any]
) -> Dict[str, Any]:
    """Create a modified patient profile for 'What-If' prevention simulation."""
    sim = dict(base_profile)
    if modifications.get("quit_smoking"):
        if str(sim.get("smoking_status", "")).lower() == "current":
            sim["smoking_status"] = "former"
            sim["pack_years"] = max(0.0, float(sim.get("pack_years", 10) or 10) * 0.4)
        elif str(sim.get("smoking_status", "")).lower() == "secondhand":
            sim["smoking_status"] = "never"
    if modifications.get("zero_alcohol"):
        sim["alcohol_units_week"] = 0
    if modifications.get("healthy_bmi"):
        current_bmi = float(sim.get("bmi", 26) or 26)
        if current_bmi > 23.5:
            sim["bmi"] = 23.0
    if modifications.get("regular_exercise"):
        sim["exercise_minutes_week"] = max(180, float(sim.get("exercise_minutes_week", 0) or 0))
    if modifications.get("high_fiber_diet"):
        sim["diet_quality"] = "high_fiber"
        sim["processed_meat_freq"] = "rare"
    if modifications.get("vaccinations"):
        vax = set(sim.get("vaccinations", []) or [])
        vax.update(["hpv_vaccine", "hbv_vaccine"])
        sim["vaccinations"] = sorted(vax)
    if modifications.get("uv_protection"):
        sim["sun_exposure"] = "low"
    return sim


def simulate_prevention(
    base_profile: Dict[str, Any], modifications: Dict[str, Any]
) -> Dict[str, Any]:
    """Run baseline vs counterfactual risk prediction comparison."""
    baseline = predict_cancer_risk(base_profile)
    sim_profile = apply_counterfactual_changes(base_profile, modifications)
    simulated = predict_cancer_risk(sim_profile)
    return {
        "baseline_score": baseline["overall_risk_index"],
        "baseline_tier": baseline["risk_tier"],
        "simulated_score": simulated["overall_risk_index"],
        "simulated_tier": simulated["risk_tier"],
        "score_reduction": round(baseline["overall_risk_index"] - simulated["overall_risk_index"], 1),
        "simulated_result": simulated,
    }
