"""
SV OncoPredict AI - Context-Aware, Concise Oncology Chat Assistant.

Uses Gemini API (gemini-2.5-flash) via standard-library urllib when GEMINI_API_KEY
is configured, and falls back to a comprehensive, brief clinical NLP/knowledge
responder that answers individual questions concisely and accurately.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List

from knowledge_base import CANCER_TYPES, TREATMENT_MODALITIES
from model_engine import predict_cancer_risk

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

_CANCER_KEYWORDS = {
    "lung": ("lung", "nsclc", "sclc", "radon", "asbestos", "hemoptysis", "ldct"),
    "breast": ("breast", "mammogram", "her2", "lumpectomy", "mastectomy", "ductal"),
    "colorectal": ("colon", "colorectal", "rectal", "bowel", "polyp", "colonoscopy", "fit test"),
    "prostate": ("prostate", "gleason", "urinary", "androgen"),
    "melanoma": ("skin", "melanoma", "mole", "sunburn", "uv", "abcde", "braf"),
    "cervical": ("cervical", "cervix", "pap", "cin"),
    "liver": ("liver", "hepatocellular", "hcc", "hepatitis", "hbv", "hcv", "cirrhosis"),
    "stomach": ("stomach", "gastric", "pylori", "h. pylori"),
    "pancreatic": ("pancreas", "pancreatic", "pdac", "jaundice", "whipple"),
    "leukemia": ("leukemia", "aml", "cml", "all", "cll", "marrow", "blast", "benzene"),
    "lymphoma": ("lymphoma", "hodgkin", "lymph node", "night sweats"),
    "oral": ("oral", "mouth", "throat", "oropharyngeal", "tongue", "tonsil"),
}

_BIOMARKER_INFO = {
    "psa": ("PSA (Prostate-Specific Antigen)", "Blood protein marker; >=4.0 ng/mL warrants prostate MRI/urology review (can also rise in benign enlargement or prostatitis)."),
    "cea": ("CEA (Carcinoembryonic Antigen)", "Blood marker monitored in colorectal/GI cancers (>5.0 ng/mL prompts GI/imaging correlation; not a standalone screening test)."),
    "afp": ("AFP (Alpha-Fetoprotein)", "Serum marker paired with liver ultrasound every 6 months in cirrhosis/chronic HBV (>20 ng/mL prompts liver MRI/CT)."),
    "brca": ("BRCA1 / BRCA2", "DNA repair genes; pathogenic variants raise breast, ovarian, prostate, and pancreatic risk and qualify for MRI screening and PARP inhibitors."),
    "lynch": ("Lynch Syndrome (MLH1/MSH2/MSH6)", "Hereditary DNA mismatch repair defect causing MSI-H tumors (elevated colorectal/endometrial risk; responds strongly to immunotherapy)."),
    "her2": ("HER2", "Growth receptor tested on breast/gastric biopsies; HER2+ tumors respond to targeted therapies such as Trastuzumab and T-DXd."),
    "egfr": ("EGFR", "Driver mutation seen often in non-smoker lung adenocarcinoma; treated with oral targeted TKIs (e.g., Osimertinib)."),
    "pd-l1": ("PD-L1 / MSI-H", "Immune biomarkers predicting strong response to checkpoint immunotherapy (Pembrolizumab, Nivolumab)."),
    "crp": ("hs-CRP", "General inflammation marker (>10 mg/L indicates elevated systemic inflammatory tone)."),
}


def _build_context_summary(profile: Dict[str, Any], prediction: Dict[str, Any]) -> str:
    top_cancers = prediction.get("cancer_breakdown") or []
    top3 = ", ".join(f"{c['name']} ({c['score']}% - {c['tier']})" for c in top_cancers[:3])
    drivers = prediction.get("feature_attributions") or []
    top_drivers = ", ".join(
        f"{d['label']} ({'+' if d['points'] >= 0 else ''}{d['points']} pts)"
        for d in drivers[:5]
    )
    alerts = ", ".join(a.get("title", "") for a in (prediction.get("interaction_alerts") or []))
    flags = ", ".join(prediction.get("triage_flags") or []) or "None"
    opt = ", ".join(f"{o['label']} (-{o['delta_pts']} pts)" for o in (prediction.get("optimal_action_path") or []))
    return (
        f"Patient Profile: Age {profile.get('age', '--')}, Sex {profile.get('sex', '--')}, "
        f"BMI {prediction.get('bmi', '--')}, Smoking: {profile.get('smoking_status', 'never')} "
        f"({profile.get('pack_years', 0)} pack-yrs), Alcohol: {profile.get('alcohol_units_week', 0)} units/wk, "
        f"Exercise: {profile.get('exercise_minutes_week', 0)} min/wk.\n"
        f"Current Assessment: Risk Index {prediction.get('overall_risk_index')}/100 "
        f"({prediction.get('risk_tier')}), {prediction.get('relative_risk_multiplier')}x baseline, "
        f"Triage: {prediction.get('triage_level')}, Active Flags: {flags}.\n"
        f"Top Pathways: {top3}.\n"
        f"Main Drivers: {top_drivers or 'Baseline only'}.\n"
        f"Synergy Alerts: {alerts or 'None'}.\n"
        f"Top Optimization Steps: {opt or 'Profile already optimal'}."
    )


def _call_gemini(
    message: str,
    history: List[Dict[str, str]],
    context_summary: str,
    api_key: str,
) -> str:
    system_instruction = (
        "You are SV OncoPredict AI, a concise, empathetic oncology education assistant. "
        "Keep answers brief, scannable (3-5 short bullet points or 2-3 crisp sentences), and directly answer "
        "the exact question asked. Use the patient's profile context below when relevant. "
        "Remind the user gently that this is educational guidance, not a diagnosis.\n\n"
        f"{context_summary}"
    )

    contents: List[Dict[str, Any]] = []
    for turn in history[-8:]:
        role = "model" if turn.get("role") == "assistant" else "user"
        text = str(turn.get("text", "")).strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError("Empty response from Gemini API")
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            raise RuntimeError("No text returned by Gemini API")
        return text


def _brief_cancer_reply(cancer: Dict[str, Any], q: str) -> Dict[str, Any]:
    """Return a concise, focused answer tailored to the user's specific sub-question."""
    name = cancer["name"]

    if any(w in q for w in ("symptom", "sign", "feel", "pain", "notice", "detect", "early")):
        syms = "\n".join(f"- {s}" for s in cancer["symptoms"][:4])
        reply = f"**{name} — Key Warning Signs:**\n{syms}\n\n**Early Screening:** {cancer['screening']}"
    elif any(w in q for w in ("cause", "how", "come", "start", "develop", "reason", "why")):
        steps = "\n".join(f"- **{s['step']}:** {s['detail'].split('.')[0]}." for s in cancer["how_it_comes"])
        causes = ", ".join(cancer["common_causes"][:3])
        reply = f"**How {name} Commonly Develops:**\n{steps}\n\n**Top Causes:** {causes}."
    elif any(w in q for w in ("treat", "cure", "therapy", "chemo", "surgery", "radiation", "medicine")):
        reply = (
            f"**{name} — Brief Treatment Summary:**\n"
            f"- **Early (Localized):** {cancer['treatments']['localized'][0]}\n"
            f"- **Locally Advanced:** {cancer['treatments']['locally_advanced'][0]}\n"
            f"- **Metastatic (Stage IV):** {cancer['treatments']['metastatic'][0]}\n"
            f"- **Biomarkers:** {', '.join(cancer['biomarkers'][:5])}"
        )
    elif any(w in q for w in ("screen", "test", "check", "diagnos", "biomarker")):
        reply = (
            f"**{name} — Screening & Key Markers:**\n"
            f"- **Screening:** {cancer['screening']}\n"
            f"- **Biomarkers:** {', '.join(cancer['biomarkers'])}"
        )
    else:
        reply = (
            f"**{name}** ({cancer['category']} · {cancer['system']})\n"
            f"- **Overview:** {cancer['summary']}\n"
            f"- **Main Causes:** {'; '.join(cancer['common_causes'][:3])}\n"
            f"- **Key Symptoms:** {'; '.join(cancer['symptoms'][:3])}\n"
            f"- **Screening:** {cancer['screening']}\n"
            f"- **Early Treatment:** {cancer['treatments']['localized'][0]}"
        )

    return {
        "reply": reply,
        "suggestions": [
            f"{cancer['id'].title()} cancer symptoms?",
            f"How is {cancer['id']} cancer treated?",
            "Explain my current risk score",
        ],
    }


def _knowledge_fallback_reply(
    message: str,
    profile: Dict[str, Any],
    prediction: Dict[str, Any],
    history: List[Dict[str, str]],
) -> Dict[str, Any]:
    q = message.lower().strip()
    top_cancers = prediction.get("cancer_breakdown") or []
    drivers = prediction.get("feature_attributions") or []
    opt_path = prediction.get("optimal_action_path") or []
    screenings = prediction.get("screening_checklist") or []
    flags = prediction.get("triage_flags") or []

    if q in ("hi", "hello", "hey", "hii", "good morning", "good evening"):
        return {
            "reply": (
                f"Hi! Your current profile is **{prediction.get('overall_risk_index')}/100 ({prediction.get('risk_tier')})**. "
                "Ask me anything—about your score, specific cancer symptoms or causes, screenings, prevention, or treatments."
            ),
            "suggestions": ["Explain my current risk score", "Generate doctor visit questions", "How can I lower my risk?"],
        }
    if any(w in q for w in ("thank", "thanks", "helpful", "nice", "ok", "okay")) and len(q.split()) <= 5:
        return {
            "reply": "You're welcome! Ask anytime if you want a quick check on any cancer type, biomarker, symptom, or prevention step.",
            "suggestions": ["Generate doctor visit questions", "Explain cancer stages", "How can I lower my risk?"],
        }

    for bkey, (btitle, bdesc) in _BIOMARKER_INFO.items():
        if bkey in q:
            return {
                "reply": f"**{btitle}:**\n- {bdesc}",
                "suggestions": ["Explain my current risk score", "Generate doctor visit questions", "Is cancer hereditary?"],
            }

    if any(w in q for w in ("doctor", "physician", "visit", "appointment", "ask", "checklist")):
        top_site = top_cancers[0] if top_cancers else None
        bullets = []
        if flags:
            bullets.append(f"- \"I noticed active flags (**{', '.join(flags)}**)—what diagnostic test should we schedule first?\"")
        for s in screenings[:2]:
            bullets.append(f"- \"Am I due for **{s['cancer']}** screening ({s['action']})?\"")
        if not screenings:
            bullets.append("- \"Based on my age and history, when should routine cancer screenings begin?\"")
        if opt_path:
            bullets.append(f"- \"What support do you recommend to start **{opt_path[0]['label']}**?\"")
        if top_site:
            bullets.append(f"- \"Are any baseline labs or markers (**{', '.join(top_site.get('biomarkers', [])[:3])}** ) appropriate for me?\"")
        return {
            "reply": f"**Key Questions for Your Doctor ({prediction.get('overall_risk_index')}/100 Profile):**\n" + "\n".join(bullets),
            "suggestions": ["Explain my current risk score", "How can I lower my risk?", "Explain cancer stages"],
        }

    if any(w in q for w in ("my risk", "score", "profile", "result", "explain", "driver", "why is my", "triage")):
        top2 = " · ".join(f"**{c['name']}** ({c['score']}%)" for c in top_cancers[:2])
        drv = "\n".join(
            f"- **{d['label']}** ({'+' if d['points'] >= 0 else ''}{d['points']:.1f} pts)"
            for d in drivers[:4]
        ) or "- Baseline age/sex profile only"
        next_step = (
            f"**Best Next Action:** {opt_path[0]['label']} (**-{opt_path[0]['delta_pts']} pts**)."
            if opt_path
            else "**Status:** Your modifiable lifestyle factors are already well optimized."
        )
        return {
            "reply": (
                f"**Risk Summary:** **{prediction.get('overall_risk_index')}/100 ({prediction.get('risk_tier')})** "
                f"· {prediction.get('relative_risk_multiplier')}x baseline\n"
                f"**Top Pathways:** {top2}\n\n"
                f"**Main Drivers:**\n{drv}\n\n"
                f"{next_step}"
            ),
            "suggestions": [
                "How can I lower my risk?",
                "Generate doctor visit questions",
                f"How does {top_cancers[0]['id']} cancer develop?" if top_cancers else "How does lung cancer develop?",
            ],
        }

    matched_cancer = None
    for cid, kws in _CANCER_KEYWORDS.items():
        if any(kw in q for kw in kws):
            matched_cancer = next((c for c in CANCER_TYPES if c["id"] == cid), None)
            if matched_cancer:
                break

    if not matched_cancer and history:
        last_bot = " ".join(m.get("text", "").lower() for m in history[-2:] if m.get("role") == "assistant")
        for cid, kws in _CANCER_KEYWORDS.items():
            if any(kw in last_bot for kw in kws):
                matched_cancer = next((c for c in CANCER_TYPES if c["id"] == cid), None)
                if matched_cancer:
                    break

    if matched_cancer:
        return _brief_cancer_reply(matched_cancer, q)

    if any(w in q for w in ("stage", "staging", "metastatic", "localized", "biopsy", "diagnos")):
        return {
            "reply": (
                "**Cancer Stages in Brief:**\n"
                "- **Stage 0 / I (Localized):** Confined to origin; highest cure rates via surgery/ablation.\n"
                "- **Stage II / III (Locally Advanced):** Larger or in nearby lymph nodes; often surgery + radiation/chemo.\n"
                "- **Stage IV (Metastatic):** Distant spread; treated with immunotherapy, targeted drugs, hormone therapy, or chemo.\n"
                "- **Diagnosis:** Confirmed only via tissue **biopsy**—never by a risk score alone."
            ),
            "suggestions": ["Explain cancer treatment options", "Generate doctor visit questions"],
        }

    if any(w in q for w in ("genetic", "hereditary", "inherit", "family", "dna", "mutation")):
        return {
            "reply": (
                "**Genetics vs. Environment in Brief:**\n"
                "- **~5–10% of cancers** stem from inherited variants (`BRCA1/2`, `Lynch`, `TP53`).\n"
                "- **~90% arise from acquired DNA damage** over life (aging, tobacco, UV, chronic inflammation, viruses).\n"
                "- **40–50% are preventable** via healthy habits, `HPV`/`Hep B` vaccines, and screening."
            ),
            "suggestions": ["What is BRCA?", "How can I lower my risk?", "Which screenings do I need?"],
        }

    if any(w in q for w in ("sugar", "sweet", "glucose")):
        return {
            "reply": (
                "**Does Sugar Cause Cancer?**\n"
                "- Eating sugar does **not** directly cause cancer, but excess sugar drives weight gain and high insulin/IGF-1, raising risk for obesity-linked cancers (colon, breast, liver, pancreas).\n"
                "- Focus on whole foods, >=30g fiber/day, and healthy BMI."
            ),
            "suggestions": ["How can I lower my risk?", "Explain my current risk score"],
        }
    if any(w in q for w in ("stress", "anxiety", "contagious", "spread person")):
        return {
            "reply": (
                "**Quick Clinical Facts:**\n"
                "- Cancer is **not contagious** (cannot spread person-to-person), though oncogenic viruses (`HPV`, `Hep B`) are preventable via vaccines.\n"
                "- Chronic stress doesn't directly mutate DNA, but can worsen sleep, smoking, or inflammation."
            ),
            "suggestions": ["How can I lower my risk?", "Explain my current risk score"],
        }
    if any(w in q for w in ("bmi", "weight", "obesity")):
        return {
            "reply": (
                f"**BMI & Cancer Risk (Your BMI: {prediction.get('bmi')}):**\n"
                "- Excess visceral fat elevates insulin, inflammation, and estrogen, raising risk for 13+ cancers.\n"
                "- Target **BMI 18.5–24.9** with 150–300 min/week activity and high-fiber nutrition."
            ),
            "suggestions": ["How can I lower my risk?", "Explain my current risk score"],
        }
    if any(w in q for w in ("smoke", "smoking", "tobacco", "quit", "vape", "cigarette")):
        return {
            "reply": (
                "**Smoking & Cessation Impact:**\n"
                "- Tobacco carries 70+ carcinogens driving ~80–85% of lung cancers plus pancreatic, oral, stomach, and colon risk.\n"
                "- **Quitting works fast:** Within **10 years**, excess lung cancer risk drops by roughly **50%**."
            ),
            "suggestions": ["How does lung cancer develop?", "How can I lower my risk?"],
        }

    if any(w in q for w in ("prevent", "reduce", "lower", "diet", "exercise", "vaccine", "lifestyle", "stop", "hpv", "alcohol")):
        top_opt = "\n".join(f"- **{o['label']}** (-{o['delta_pts']} pts)" for o in opt_path[:3]) or "- Keep up your current preventive habits and screenings."
        return {
            "reply": (
                f"**Top Ways to Lower Your Risk:**\n{top_opt}\n\n"
                "**Core Pillars:** Zero tobacco, limit/avoid alcohol, 150–300 min/wk exercise, >=30g fiber/day, `HPV` + `Hep B` vaccines, SPF 30+."
            ),
            "suggestions": ["Which screenings do I need?", "Explain my current risk score", "Generate doctor visit questions"],
        }

    if any(w in q for w in ("screen", "checkup", "when should i")):
        scr = "\n".join(f"- **{s['cancer']}:** {s['action']}" for s in screenings[:4]) or "- No extra risk-triggered screenings overdue; keep annual wellness visits."
        return {
            "reply": f"**Recommended Screenings for Your Profile:**\n{scr}",
            "suggestions": ["Generate doctor visit questions", "Explain my current risk score"],
        }

    if any(w in q for w in ("symptom", "warning", "red flag", "sign")):
        return {
            "reply": (
                "**Red-Flag Symptoms Worth Prompt Doctor Review:**\n"
                "- Persistent cough >3 wks or coughing blood; non-healing mouth ulcer >3 wks\n"
                "- New breast/neck/axillary lump or skin dimpling\n"
                "- Rectal bleeding, bowel change, or unexplained >5% weight loss\n"
                "- Changing `ABCDE` mole, painless jaundice, or abnormal post-menopausal bleeding"
            ),
            "suggestions": ["Generate doctor visit questions", "Explain my current risk score"],
        }

    if any(w in q for w in ("treat", "chemo", "radiation", "immuno", "surgery", "targeted", "therapy", "car-t", "hormone")):
        mods = "\n".join(f"- **{m['name']}:** {m['role']}" for m in TREATMENT_MODALITIES)
        return {
            "reply": f"**Main Cancer Treatment Modalities:**\n{mods}\n\nCheck the **Treatment Suggestions** tab for exact stage-by-stage options.",
            "suggestions": ["How is lung cancer treated?", "How is breast cancer treated?", "Explain cancer stages"],
        }

    top_name = top_cancers[0]["name"] if top_cancers else "key pathways"
    return {
        "reply": (
            f"Based on your profile (**{prediction.get('overall_risk_index')}/100 · {prediction.get('risk_tier')}**, top focus: **{top_name}**):\n"
            f"- **Main Factor:** {drivers[0]['label'] if drivers else 'Age & routine screening'}\n"
            f"- **Fastest Risk Drop:** {opt_path[0]['label'] + ' (-' + str(opt_path[0]['delta_pts']) + ' pts)' if opt_path else 'Maintain current preventive habits'}\n\n"
            "Ask about any **cancer name** (*breast, lung, colon*), **biomarker** (*PSA, BRCA, CEA*), **symptoms**, **prevention**, or **treatments**."
        ),
        "suggestions": [
            "Explain my current risk score",
            "Generate doctor visit questions",
            "What are cancer red-flag symptoms?",
            "Explain cancer stages",
        ],
    }


def generate_chat_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Answer an oncology user question using Gemini API or brief clinical knowledge."""
    message = str(payload.get("message", "")).strip()
    if not message:
        return {"error": "Message cannot be empty"}

    profile = payload.get("profile") or {}
    history = payload.get("history") or []
    prediction = predict_cancer_risk(profile)
    context_summary = _build_context_summary(profile, prediction)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            reply_text = _call_gemini(message, history, context_summary, api_key)
            return {
                "reply": reply_text,
                "mode": "gemini",
                "model": GEMINI_MODEL,
                "suggestions": ["Generate doctor visit questions", "How can I lower my risk?", "What screenings do I need?"],
            }
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError):
            pass

    fallback = _knowledge_fallback_reply(message, profile, prediction, history)
    return {
        "reply": fallback["reply"],
        "mode": "knowledge_fallback",
        "model": "SV OncoPredict AI",
        "suggestions": fallback["suggestions"],
    }
