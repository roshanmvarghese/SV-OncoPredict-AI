"""
SV OncoPredict AI - Context-Aware Oncology Chat Assistant.

Uses Gemini API (gemini-2.5-flash) via standard-library urllib when GEMINI_API_KEY
is configured in environment variables, and falls back seamlessly to a grounded
oncology knowledge-base responder when no API key is set.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List

from knowledge_base import CANCER_TYPES, PREVENTION_PLAYBOOK, TREATMENT_MODALITIES
from model_engine import predict_cancer_risk

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

_CANCER_KEYWORDS = {
    "lung": ("lung", "nsclc", "sclc", "smoking", "radon", "asbestos", "cough", "hemoptysis"),
    "breast": ("breast", "mammogram", "brca", "her2", "lumpectomy", "mastectomy"),
    "colorectal": ("colon", "colorectal", "rectal", "bowel", "polyp", "colonoscopy", "lynch"),
    "prostate": ("prostate", "psa", "gleason", "urinary"),
    "melanoma": ("skin", "melanoma", "mole", "sunburn", "uv", "abcde", "braf"),
    "cervical": ("cervical", "cervix", "hpv", "pap"),
    "liver": ("liver", "hepatocellular", "hcc", "hepatitis", "hbv", "hcv", "cirrhosis", "afp"),
    "stomach": ("stomach", "gastric", "pylori", "h. pylori", "ulcer"),
    "pancreatic": ("pancreas", "pancreatic", "pdac", "jaundice", "whipple"),
    "leukemia": ("leukemia", "aml", "cml", "all", "cll", "marrow", "blast", "benzene"),
    "lymphoma": ("lymphoma", "hodgkin", "lymph node", "night sweats"),
    "oral": ("oral", "mouth", "throat", "oropharyngeal", "tongue", "tonsil"),
}


def _build_context_summary(profile: Dict[str, Any], prediction: Dict[str, Any]) -> str:
    top_cancers = prediction.get("cancer_breakdown") or []
    top3 = ", ".join(f"{c['name']} ({c['score']}% - {c['tier']})" for c in top_cancers[:3])
    drivers = prediction.get("feature_attributions") or []
    top_drivers = ", ".join(
        f"{d['label']} ({'+' if d['points'] >= 0 else ''}{d['points']} pts)"
        for d in drivers[:6]
    )
    alerts = ", ".join(a.get("title", "") for a in (prediction.get("interaction_alerts") or []))
    flags = ", ".join(prediction.get("triage_flags") or []) or "None"
    return (
        f"Patient Profile Summary: Age {profile.get('age', '--')}, Sex {profile.get('sex', '--')}, "
        f"BMI {prediction.get('bmi', '--')}, Smoking: {profile.get('smoking_status', 'never')} "
        f"({profile.get('pack_years', 0)} pack-yrs), Alcohol: {profile.get('alcohol_units_week', 0)} units/wk, "
        f"Exercise: {profile.get('exercise_minutes_week', 0)} min/wk.\n"
        f"Current Assessment: Overall Risk Index = {prediction.get('overall_risk_index')}/100 "
        f"({prediction.get('risk_tier')}), Relative Risk = {prediction.get('relative_risk_multiplier')}x baseline, "
        f"Triage = {prediction.get('triage_level')}, Active Flags = {flags}.\n"
        f"Top Cancer Pathways: {top3}.\n"
        f"Key Attributions: {top_drivers or 'Baseline only'}.\n"
        f"Synergy Alerts: {alerts or 'None'}."
    )


def _call_gemini(
    message: str,
    history: List[Dict[str, str]],
    context_summary: str,
    api_key: str,
) -> str:
    system_instruction = (
        "You are SV OncoPredict AI Assistant, a helpful, empathetic oncology education and clinical "
        "decision-support assistant. Answer questions clearly using plain language and structured bullet points. "
        "Use the patient's current risk profile context below when they ask about their score, screening, or prevention. "
        "Always note that you provide educational guidance—not a medical diagnosis—and advise prompt evaluation by a "
        "licensed physician if red-flag symptoms or elevated markers are present.\n\n"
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
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 700,
        },
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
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


def _knowledge_fallback_reply(
    message: str,
    profile: Dict[str, Any],
    prediction: Dict[str, Any],
) -> Dict[str, Any]:
    q = message.lower().strip()
    top_cancers = prediction.get("cancer_breakdown") or []
    drivers = prediction.get("feature_attributions") or []
    recs = prediction.get("prevention_recommendations") or []
    screenings = prediction.get("screening_checklist") or []
    flags = prediction.get("triage_flags") or []

    # 1. Check if asking about a specific cancer type
    matched_cancer = None
    for cid, kws in _CANCER_KEYWORDS.items():
        if any(kw in q for kw in kws):
            matched_cancer = next((c for c in CANCER_TYPES if c["id"] == cid), None)
            if matched_cancer:
                break

    if matched_cancer:
        steps = "\n".join(f"- **{s['step']}:** {s['detail']}" for s in matched_cancer["how_it_comes"])
        causes = "; ".join(matched_cancer["common_causes"][:4])
        tx_loc = "; ".join(matched_cancer["treatments"]["localized"])
        tx_met = "; ".join(matched_cancer["treatments"]["metastatic"])
        reply = (
            f"**{matched_cancer['name']}** ({matched_cancer['category']} · {matched_cancer['system']})\n\n"
            f"{matched_cancer['summary']}\n\n"
            f"**How It Commonly Develops:**\n{steps}\n\n"
            f"**Common Causes:** {causes}\n"
            f"**Screening:** {matched_cancer['screening']}\n"
            f"**Key Biomarkers:** {', '.join(matched_cancer['biomarkers'])}\n\n"
            f"**Treatment Overview:**\n"
            f"- **Early / Localized:** {tx_loc}\n"
            f"- **Metastatic / Systemic:** {tx_met}\n\n"
            "_Note: Educational summary only—consult an oncologist or physician for diagnosis and personalized care._"
        )
        return {
            "reply": reply,
            "suggestions": [
                "Explain my current risk score",
                "What screenings are recommended for me?",
                "How can I lower my risk?",
            ],
        }

    # 2. Asking about personal score, drivers, symptoms, or screening
    if any(w in q for w in ("my risk", "score", "profile", "why", "explain", "driver", "result", "screen", "symptom", "triage")):
        top3 = "\n".join(f"- **{c['name']}:** {c['score']}% ({c['tier']})" for c in top_cancers[:3])
        drv_lines = "\n".join(
            f"- **{d['label']}** ({'+' if d['points'] >= 0 else ''}{d['points']:.1f} pts): {d['detail']}"
            for d in drivers[:5]
        ) or "- Baseline age/sex profile only."
        scr_lines = "\n".join(f"- **{s['cancer']}:** {s['action']}" for s in screenings[:4]) or "- Maintain routine annual wellness exams."
        flag_note = (
            f"\n\n**Urgent Triage Note:** Active flags reported ({', '.join(flags)}). Please schedule a prompt physician evaluation."
            if flags
            else ""
        )
        reply = (
            f"**Your Current Risk Assessment:** **{prediction.get('overall_risk_index')}/100 ({prediction.get('risk_tier')})** "
            f"· {prediction.get('relative_risk_multiplier')}x baseline risk.\n"
            f"**Triage Guidance:** {prediction.get('triage_level')}{flag_note}\n\n"
            f"**Top Focus Pathways:**\n{top3}\n\n"
            f"**Main Score Drivers & Protective Offsets:**\n{drv_lines}\n\n"
            f"**Recommended Screenings:**\n{scr_lines}"
        )
        return {
            "reply": reply,
            "suggestions": [
                "How can I lower my risk?",
                f"How does {top_cancers[0]['id']} cancer develop?" if top_cancers else "How does lung cancer develop?",
                "Explain cancer treatment options",
            ],
        }

    # 3. Asking about prevention
    if any(w in q for w in ("prevent", "reduce", "lower", "diet", "exercise", "vaccine", "lifestyle", "stop")):
        rec_lines = "\n".join(
            f"- **{r['title']} (-{r['impact_pts']} pts potential):** {r['detail']}" for r in recs[:5]
        )
        pillars = "\n".join(f"- **{p['title']}:** {p['impact']}" for p in PREVENTION_PLAYBOOK["primary"][:4])
        reply = (
            f"**Personalized Prevention Actions for Your Profile:**\n"
            f"{rec_lines or '- Continue maintaining your current protective lifestyle and up-to-date screenings.'}\n\n"
            f"**Core Evidence-Based Pillars:**\n{pillars}\n\n"
            "You can also test these changes interactively in the **Prevention & Simulator** tab."
        )
        return {
            "reply": reply,
            "suggestions": [
                "Explain my current risk score",
                "Which screenings do I need?",
                "How does colorectal cancer develop?",
            ],
        }

    # 4. Asking about treatments
    if any(w in q for w in ("treat", "chemo", "radiation", "immuno", "surgery", "targeted", "therapy", "stage")):
        mods = "\n".join(f"- **{m['name']}:** {m['role']} ({m['examples']})" for m in TREATMENT_MODALITIES)
        reply = (
            f"**Modern Oncology Treatment Modalities:**\n{mods}\n\n"
            "Open the **Treatment Suggestions** tab to compare **Localized (Stage 0–I)**, **Locally Advanced (Stage II–III)**, "
            "and **Metastatic (Stage IV)** pathways for any of the 12 cancer types."
        )
        return {
            "reply": reply,
            "suggestions": [
                "Tell me about breast cancer treatments",
                "Tell me about lung cancer",
                "Explain my current risk score",
            ],
        }

    # 5. General welcome / help response
    top_name = top_cancers[0]["name"] if top_cancers else "general pathways"
    reply = (
        f"I can help explain your **SV OncoPredict AI** assessment (currently **{prediction.get('overall_risk_index')}/100 · "
        f"{prediction.get('risk_tier')}**, top focus: **{top_name}**), how any of the 12 cancer types commonly develop, "
        f"evidence-based prevention ways, screenings, and stage-based treatment options.\n\n"
        f"Try asking a specific question such as *\"Explain my risk score\"*, *\"How does lung cancer come?\"*, "
        f"*\"How can I reduce my risk?\"*, or *\"What treatments are used for breast cancer?\"*"
    )
    return {
        "reply": reply,
        "suggestions": [
            "Explain my current risk score",
            "How does lung cancer develop?",
            "How can I lower my risk?",
            "Explain cancer treatment options",
        ],
    }


def generate_chat_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Answer an oncology user question using Gemini API or local clinical knowledge."""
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
                "suggestions": [
                    "What screenings should I discuss with my doctor?",
                    "Which lifestyle change lowers my risk most?",
                    "Explain treatment options for my top risk cancer",
                ],
            }
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError):
            # Gracefully degrade to grounded clinical knowledge if upstream API fails
            pass

    fallback = _knowledge_fallback_reply(message, profile, prediction)
    return {
        "reply": fallback["reply"],
        "mode": "knowledge_fallback",
        "model": "Clinical Knowledge Assistant",
        "suggestions": fallback["suggestions"],
    }
