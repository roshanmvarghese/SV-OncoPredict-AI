"""
Zero-dependency, cross-platform PDF 1.4 generator for OncoPredict AI.
Generates a detailed multi-page clinical risk, prevention, pathogenesis,
and treatment guidance PDF report using standard PDF Type1 Helvetica fonts.
"""

from __future__ import annotations

import datetime
import textwrap
from typing import Any, Dict, List, Tuple

from knowledge_base import CANCER_TYPES

CANCER_MAP = {c["id"]: c for c in CANCER_TYPES}

_PDF_SAFE_REPLACEMENTS = {
    "\u2014": "--",
    "\u2013": "-",
    "\u2212": "-",
    "\u00d7": "x",
    "\u00b7": "*",
    "\u2022": "-",
    "\u2265": ">=",
    "\u2264": "<=",
    "\u2192": "->",
    "\u00b0": " deg",
    "\u00b2": "^2",
    "\u00b3": "^3",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u00f6": "o",
    "\u00e9": "e",
}


def _safe_text(text: Any) -> str:
    s = str(text if text is not None else "")
    for src, dst in _PDF_SAFE_REPLACEMENTS.items():
        s = s.replace(src, dst)
    # Strip any remaining non-latin-1 characters safely
    s = s.encode("latin-1", "replace").decode("latin-1")
    return s


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class _PDFCanvas:
    """Simple A4 layout engine emitting valid PDF 1.4 content streams."""

    PAGE_W = 595.0
    PAGE_H = 842.0
    MARGIN_L = 44.0
    MARGIN_R = 44.0
    MARGIN_T = 48.0
    MARGIN_B = 48.0

    def __init__(self) -> None:
        self.pages: List[List[str]] = []
        self.y = self.PAGE_H - self.MARGIN_T
        self._new_page()

    @property
    def content_width(self) -> float:
        return self.PAGE_W - self.MARGIN_L - self.MARGIN_R

    def _new_page(self) -> None:
        self.pages.append([])
        self.y = self.PAGE_H - self.MARGIN_T

    def _ensure_space(self, needed: float) -> None:
        if self.y - needed < self.MARGIN_B:
            self._new_page()

    def _emit(self, cmd: str) -> None:
        self.pages[-1].append(cmd)

    def draw_rect(
        self,
        x: float,
        y_top: float,
        w: float,
        h: float,
        fill_rgb: Tuple[float, float, float],
        stroke_rgb: Tuple[float, float, float] | None = None,
    ) -> None:
        y_bottom = y_top - h
        r, g, b = fill_rgb
        self._emit(f"q {r:.3f} {g:.3f} {b:.3f} rg")
        if stroke_rgb:
            sr, sg, sb = stroke_rgb
            self._emit(f"{sr:.3f} {sg:.3f} {sb:.3f} RG 0.7 w {x:.2f} {y_bottom:.2f} {w:.2f} {h:.2f} re B Q")
        else:
            self._emit(f"{x:.2f} {y_bottom:.2f} {w:.2f} {h:.2f} re f Q")

    def draw_line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        rgb: Tuple[float, float, float] = (0.82, 0.86, 0.92),
        width: float = 0.7,
    ) -> None:
        r, g, b = rgb
        self._emit(f"q {r:.3f} {g:.3f} {b:.3f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S Q")

    def draw_text(
        self,
        x: float,
        y: float,
        text: str,
        font: str = "F1",
        size: float = 10.0,
        rgb: Tuple[float, float, float] = (0.08, 0.12, 0.2),
    ) -> None:
        safe = _pdf_escape(_safe_text(text))
        r, g, b = rgb
        self._emit(f"BT /{font} {size:.1f} Tf {r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {y:.2f} Td ({safe}) Tj ET")

    def add_spacer(self, pts: float = 8.0) -> None:
        self.y -= pts

    def add_section_header(self, title: str) -> None:
        self._ensure_space(34.0)
        self.add_spacer(6.0)
        self.draw_rect(
            self.MARGIN_L,
            self.y,
            self.content_width,
            22.0,
            fill_rgb=(0.91, 0.95, 0.99),
            stroke_rgb=(0.76, 0.85, 0.95),
        )
        self.draw_text(
            self.MARGIN_L + 8.0,
            self.y - 15.0,
            title,
            font="F2",
            size=11.0,
            rgb=(0.04, 0.34, 0.58),
        )
        self.y -= 28.0

    def add_wrapped_paragraph(
        self,
        text: str,
        size: float = 9.5,
        font: str = "F1",
        rgb: Tuple[float, float, float] = (0.18, 0.23, 0.32),
        indent: float = 0.0,
        leading: float = 13.5,
    ) -> None:
        approx_chars = max(30, int((self.content_width - indent) / (size * 0.51)))
        lines = textwrap.wrap(_safe_text(text), width=approx_chars) or [""]
        for line in lines:
            self._ensure_space(leading + 2.0)
            self.draw_text(self.MARGIN_L + indent, self.y, line, font=font, size=size, rgb=rgb)
            self.y -= leading

    def add_bullet(
        self,
        lead_bold: str,
        body: str,
        size: float = 9.2,
        indent: float = 10.0,
    ) -> None:
        full = f"- {lead_bold}: {body}" if lead_bold else f"- {body}"
        approx_chars = max(30, int((self.content_width - indent) / (size * 0.51)))
        lines = textwrap.wrap(_safe_text(full), width=approx_chars) or [""]
        for idx, line in enumerate(lines):
            self._ensure_space(13.5)
            font = "F2" if (idx == 0 and lead_bold and len(line) <= len(lead_bold) + 4) else "F1"
            self.draw_text(self.MARGIN_L + indent + (8.0 if idx > 0 else 0.0), self.y, line, font=font, size=size)
            self.y -= 13.0

    def finalize_bytes(self) -> bytes:
        total = len(self.pages)
        # Add consistent footer to every page
        for i, cmds in enumerate(self.pages, start=1):
            footer_y = 26.0
            cmds.append(
                f"q 0.84 0.88 0.93 RG 0.6 w {self.MARGIN_L:.2f} {footer_y + 10:.2f} m "
                f"{self.PAGE_W - self.MARGIN_R:.2f} {footer_y + 10:.2f} l S Q"
            )
            left = _pdf_escape("SV OncoPredict AI Clinical Decision-Support Report (Educational Simulation Only)")
            right = _pdf_escape(f"Page {i} of {total}")
            cmds.append(f"BT /F1 8.0 Tf 0.42 0.48 0.56 rg {self.MARGIN_L:.2f} {footer_y:.2f} Td ({left}) Tj ET")
            cmds.append(f"BT /F1 8.0 Tf 0.42 0.48 0.56 rg {self.PAGE_W - self.MARGIN_R - 55:.2f} {footer_y:.2f} Td ({right}) Tj ET")

        # Assemble PDF objects:
        # 1: Catalog, 2: Pages, 3: F1 Helvetica, 4: F2 Helvetica-Bold, then pairs of Page + Stream
        objects: List[bytes] = []
        objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")

        page_obj_nums = [5 + i * 2 for i in range(total)]
        kids_str = " ".join(f"{n} 0 R" for n in page_obj_nums)
        objects.append(f"<< /Type /Pages /Kids [{kids_str}] /Count {total} >>".encode("latin-1"))
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

        for idx, cmds in enumerate(self.pages):
            page_num = 5 + idx * 2
            stream_num = page_num + 1
            stream_bytes = "\n".join(cmds).encode("latin-1", "replace")
            page_dict = (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {int(self.PAGE_W)} {int(self.PAGE_H)}] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {stream_num} 0 R >>"
            ).encode("latin-1")
            stream_obj = (
                f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
                + stream_bytes
                + b"\nendstream"
            )
            objects.append(page_dict)
            objects.append(stream_obj)

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: List[int] = [0]
        for idx, obj_body in enumerate(objects, start=1):
            offsets.append(len(out))
            out.extend(f"{idx} 0 obj\n".encode("latin-1"))
            out.extend(obj_body)
            out.extend(b"\nendobj\n")

        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

        out.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref_pos}\n%%EOF\n"
            ).encode("latin-1")
        )
        return bytes(out)


def _tier_rgb(tier: str) -> Tuple[float, float, float]:
    if tier == "High Priority":
        return (0.82, 0.16, 0.16)
    if tier == "Elevated":
        return (0.88, 0.42, 0.06)
    if tier == "Moderate":
        return (0.74, 0.50, 0.04)
    return (0.06, 0.58, 0.38)


def build_detailed_pdf_report(profile: Dict[str, Any], prediction: Dict[str, Any]) -> bytes:
    """Build a multi-page clinical risk, pathogenesis, prevention & treatment PDF."""
    pdf = _PDFCanvas()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    # Top Title Banner with SV Logo Emblem
    pdf.draw_rect(pdf.MARGIN_L, pdf.y, pdf.content_width, 54.0, fill_rgb=(0.06, 0.16, 0.30))
    pdf.draw_rect(pdf.MARGIN_L + 12.0, pdf.y - 10.0, 34.0, 34.0, fill_rgb=(0.05, 0.65, 0.91), stroke_rgb=(0.65, 0.88, 0.99))
    pdf.draw_text(pdf.MARGIN_L + 19.0, pdf.y - 31.5, "SV", font="F2", size=14.0, rgb=(1.0, 1.0, 1.0))
    pdf.draw_text(pdf.MARGIN_L + 58.0, pdf.y - 22.0, "SV OncoPredict AI -- Detailed Clinical Risk & Oncology Report", font="F2", size=13.5, rgb=(1.0, 1.0, 1.0))
    pdf.draw_text(pdf.MARGIN_L + 58.0, pdf.y - 40.0, f"Generated: {now_str}   |   Clinical Risk, Prevention & Treatment Summary", font="F1", size=9.0, rgb=(0.80, 0.89, 0.98))
    pdf.y -= 64.0

    pdf.add_wrapped_paragraph(
        "MEDICAL DISCLAIMER: This report summarizes an educational risk simulation combining epidemiological hazard models, carcinogen synergy rules, and clinical symptom triage. It is NOT a medical diagnosis. Share with a licensed physician or oncologist for personalized screening and care.",
        size=8.5,
        rgb=(0.40, 0.45, 0.54),
        leading=11.5,
    )

    # 1. Executive Risk Summary
    pdf.add_section_header("1. Executive Risk Assessment & Triage Summary")
    score = prediction.get("overall_risk_index", 0)
    tier = prediction.get("risk_tier", "Low")
    rel = prediction.get("relative_risk_multiplier", 1.0)
    bmi = prediction.get("bmi", profile.get("bmi", "--"))
    triage_level = prediction.get("triage_level", "Routine Prevention")
    triage_summary = prediction.get("triage_summary", "")

    pdf._ensure_space(46.0)
    pdf.draw_rect(pdf.MARGIN_L, pdf.y, pdf.content_width, 40.0, fill_rgb=(0.97, 0.98, 1.0), stroke_rgb=(0.82, 0.87, 0.94))
    pdf.draw_text(pdf.MARGIN_L + 12.0, pdf.y - 16.0, f"Overall Risk Index: {score} / 100", font="F2", size=12.0, rgb=_tier_rgb(tier))
    pdf.draw_text(pdf.MARGIN_L + 215.0, pdf.y - 16.0, f"Risk Tier: {tier}", font="F2", size=11.0, rgb=_tier_rgb(tier))
    pdf.draw_text(pdf.MARGIN_L + 375.0, pdf.y - 16.0, f"Relative Risk: {rel}x Baseline", font="F2", size=10.5)
    pdf.draw_text(pdf.MARGIN_L + 12.0, pdf.y - 32.0, f"Triage Guidance: {triage_level}   |   BMI: {bmi} kg/m^2   |   Active Flags: {len(prediction.get('triage_flags', []))}", font="F1", size=9.2, rgb=(0.2, 0.25, 0.34))
    pdf.y -= 48.0
    if triage_summary:
        pdf.add_wrapped_paragraph(triage_summary, size=9.3)

    # 2. Patient Clinical & Exposure Profile
    pdf.add_section_header("2. Patient Clinical & Exposure Profile")
    hazards = ", ".join(profile.get("occupational_hazards") or []) or "None reported"
    infections = ", ".join(profile.get("infections") or []) or "None reported"
    vax = ", ".join(profile.get("vaccinations") or []) or "None recorded"
    fam = ", ".join(profile.get("family_history") or []) or "None reported"
    genes = ", ".join(profile.get("genetic_mutations") or []) or "None reported"
    syms = ", ".join(profile.get("symptoms") or []) or "None reported"
    bio = profile.get("biomarkers") or {}
    bio_items = [f"{k.upper()}={v}" for k, v in bio.items() if str(v).strip() != ""]
    bio_str = ", ".join(bio_items) if bio_items else "Not entered"

    pdf.add_bullet("Demographics & Biometrics", f"Age {profile.get('age', '--')} yrs, Biological Sex: {str(profile.get('sex', '--')).title()}, Height {profile.get('height_cm', '--')} cm, Weight {profile.get('weight_kg', '--')} kg (BMI {bmi})")
    pdf.add_bullet("Tobacco & Alcohol", f"Smoking: {profile.get('smoking_status', 'never')} ({profile.get('pack_years', 0)} pack-years); Alcohol: {profile.get('alcohol_units_week', 0)} units/week")
    pdf.add_bullet("Exercise, Diet & UV", f"Exercise: {profile.get('exercise_minutes_week', 0)} min/week; Diet: {profile.get('diet_quality', 'moderate')}; Processed meat: {profile.get('processed_meat_freq', 'occasional')}; Sun exposure: {profile.get('sun_exposure', 'moderate')} ({profile.get('sunburns_history', 0)} sunburns)")
    pdf.add_bullet("Environmental / Occupational", hazards)
    pdf.add_bullet("Infections & Vaccines", f"Infections: {infections} | Vaccinations: {vax}")
    pdf.add_bullet("Family History & Genetics", f"Family history: {fam} | Known germline mutations: {genes}")
    pdf.add_bullet("Active Symptoms & Biomarkers", f"Symptoms: {syms} | Lab Biomarkers: {bio_str}")

    # 3. Synergistic Alerts (if any)
    alerts = prediction.get("interaction_alerts") or []
    if alerts:
        pdf.add_section_header("3. Non-Linear Carcinogen Synergy Alerts")
        for al in alerts:
            pdf.add_bullet(al.get("title", "Synergy Alert"), al.get("detail", ""))

    # 4. Cancer-Type Specific Risk Profile
    sec_num = 4 if alerts else 3
    pdf.add_section_header(f"{sec_num}. Cancer-Type Specific Risk Breakdown")
    breakdown = prediction.get("cancer_breakdown") or []
    for item in breakdown:
        pdf._ensure_space(28.0)
        cname = item.get("name", "")
        cscore = item.get("score", 0)
        ctier = item.get("tier", "Low")
        drivers = ", ".join(item.get("drivers") or [])
        pdf.draw_text(pdf.MARGIN_L + 4.0, pdf.y, f"{cname}", font="F2", size=9.6)
        pdf.draw_text(pdf.MARGIN_L + 345.0, pdf.y, f"{cscore}% ({ctier})", font="F2", size=9.6, rgb=_tier_rgb(ctier))
        pdf.y -= 12.5
        pdf.add_wrapped_paragraph(f"Key Drivers: {drivers} | Screening: {item.get('screening', '')}", size=8.5, indent=10.0, leading=11.0, rgb=(0.30, 0.36, 0.45))

    # 5. Explainable AI (XAI) Attributions
    sec_num += 1
    pdf.add_section_header(f"{sec_num}. Explainable AI (XAI) Factor Attributions")
    for attr in (prediction.get("feature_attributions") or [])[:12]:
        pts = float(attr.get("points", 0))
        sign = "+" if pts >= 0 else ""
        pdf.add_bullet(
            f"{attr.get('label', '')} [{sign}{pts:.1f} pts, {attr.get('category', '')}]",
            attr.get("detail", ""),
        )

    # 6. Personalized Screening & Prevention Plan
    sec_num += 1
    pdf.add_section_header(f"{sec_num}. Personalized Screening & Prevention Plan")
    screenings = prediction.get("screening_checklist") or []
    if screenings:
        for s in screenings:
            pdf.add_bullet(f"{s.get('cancer', '')} ({s.get('priority', 'Standard')} Priority)", s.get("action", ""))
    else:
        pdf.add_wrapped_paragraph("No age- or risk-triggered screenings currently flagged; maintain annual wellness checks.")
    pdf.add_spacer(4.0)
    for rec in prediction.get("prevention_recommendations") or []:
        pdf.add_bullet(f"{rec.get('title', '')} (-{rec.get('impact_pts', 0)} pts potential)", rec.get("detail", ""))

    # 7. Deep-Dive on Top 3 Risk Cancers (How It Comes + Treatment Suggestions)
    sec_num += 1
    pdf.add_section_header(f"{sec_num}. Pathogenesis & Treatment Suggestions (Top Focus Cancers)")
    for item in breakdown[:3]:
        cid = item.get("id")
        cmeta = CANCER_MAP.get(cid)
        if not cmeta:
            continue
        pdf._ensure_space(45.0)
        pdf.add_spacer(4.0)
        pdf.draw_text(
            pdf.MARGIN_L,
            pdf.y,
            f"{cmeta['name']}  [Profile Risk: {item.get('score')}% - {item.get('tier')}]",
            font="F2",
            size=10.5,
            rgb=(0.04, 0.34, 0.58),
        )
        pdf.y -= 14.0
        pdf.add_wrapped_paragraph(cmeta.get("summary", ""), size=9.0, leading=12.0)
        pdf.add_wrapped_paragraph("How It Commonly Develops:", font="F2", size=9.0, leading=12.0)
        for step in cmeta.get("how_it_comes", []):
            pdf.add_bullet(step.get("step", ""), step.get("detail", ""), size=8.6, indent=12.0)
        pdf.add_wrapped_paragraph(
            f"Common Causes: {'; '.join(cmeta.get('common_causes', []))}",
            size=8.6,
            leading=11.5,
            indent=6.0,
        )
        pdf.add_wrapped_paragraph(
            f"Key Biomarkers: {', '.join(cmeta.get('biomarkers', []))}",
            size=8.6,
            font="F2",
            leading=11.5,
            indent=6.0,
        )
        tx = cmeta.get("treatments", {})
        pdf.add_bullet("Stage 0/I Localized Treatments", " | ".join(tx.get("localized", [])), size=8.6, indent=10.0)
        pdf.add_bullet("Stage II-III Locally Advanced", " | ".join(tx.get("locally_advanced", [])), size=8.6, indent=10.0)
        pdf.add_bullet("Stage IV Metastatic / Systemic", " | ".join(tx.get("metastatic", [])), size=8.6, indent=10.0)
        pdf.add_spacer(4.0)

    return pdf.finalize_bytes()
