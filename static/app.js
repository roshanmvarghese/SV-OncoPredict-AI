(() => {
  "use strict";

  const STATE = {
    knowledge: window.ONCO_DATA || {
      cancer_types: [],
      prevention: { primary: [], screening_schedule: [] },
      treatment_modalities: [],
      presets: {},
    },
    lastPrediction: null,
    selectedCancerId: "lung",
    selectedTreatmentCancerId: "lung",
    selectedTreatmentStage: "localized",
    activePaneIndex: 0,
    apiConnected: false,
  };

  const PANES = [
    "pane-demo",
    "pane-lifestyle",
    "pane-infections",
    "pane-genetics",
    "pane-clinical",
  ];

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function escapeHtml(str) {
    return String(str)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function tierClass(tier) {
    if (tier === "High Priority") return "tier-High";
    if (tier === "Elevated") return "tier-Elevated";
    if (tier === "Moderate") return "tier-Moderate";
    return "tier-Low";
  }

  function scoreColor(score) {
    if (score >= 68) return "var(--danger)";
    if (score >= 45) return "var(--elevated-orange)";
    if (score >= 24) return "var(--warning)";
    return "var(--success)";
  }

  /* ---------- Navigation, Toast & Theme ---------- */
  let toastTimer = null;
  function showToast(msg) {
    const el = $("#toastNotice");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2600);
  }

  function switchView(viewName) {
    $$(".nav-pill").forEach((btn) => {
      const active = btn.dataset.view === viewName;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });
    $$(".mobile-nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === viewName);
    });
    $$(".view-section").forEach((sec) => {
      sec.classList.toggle("active", sec.id === `view-${viewName}`);
    });
    if (window.innerWidth <= 768) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
    if (viewName === "prevention") {
      runSimulation();
    }
  }

  function initTheme() {
    const saved = localStorage.getItem("oncopredict-theme");
    if (saved === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
      $("#themeToggleBtn").textContent = "Light Mode";
    }
    $("#themeToggleBtn").addEventListener("click", () => {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      if (isDark) {
        document.documentElement.removeAttribute("data-theme");
        localStorage.setItem("oncopredict-theme", "light");
        $("#themeToggleBtn").textContent = "Dark Mode";
      } else {
        document.documentElement.setAttribute("data-theme", "dark");
        localStorage.setItem("oncopredict-theme", "dark");
        $("#themeToggleBtn").textContent = "Light Mode";
      }
    });
  }

  /* ---------- Form Reading & Presets ---------- */
  function updateLiveChips() {
    const age = Number($("#age").value);
    const h = Number($("#height_cm").value) || 170;
    const w = Number($("#weight_kg").value) || 70;
    const bmi = w / Math.pow(Math.max(1, h / 100), 2);
    $("#ageChip").textContent = `${age} yrs`;
    $("#bmiLiveChip").textContent = `BMI ${bmi.toFixed(1)}`;
    $("#packYearsChip").textContent = $("#pack_years").value;
    $("#alcoholChip").textContent = $("#alcohol_units_week").value;
    $("#exerciseChip").textContent = $("#exercise_minutes_week").value;
    $("#sunburnChip").textContent = $("#sunburns_history").value;
  }

  function getCheckedValues(name) {
    return $$(`input[name="${name}"]:checked`).map((el) => el.value);
  }

  function setCheckedValues(name, values) {
    const set = new Set(values || []);
    $$(`input[name="${name}"]`).forEach((el) => {
      el.checked = set.has(el.value);
    });
  }

  function readFormProfile() {
    const h = Number($("#height_cm").value) || 170;
    const w = Number($("#weight_kg").value) || 70;
    const bmi = Number((w / Math.pow(Math.max(1, h / 100), 2)).toFixed(1));
    return {
      age: Number($("#age").value),
      sex: $("#sex").value,
      height_cm: h,
      weight_kg: w,
      bmi,
      smoking_status: $("#smoking_status").value,
      pack_years: Number($("#pack_years").value),
      alcohol_units_week: Number($("#alcohol_units_week").value),
      exercise_minutes_week: Number($("#exercise_minutes_week").value),
      diet_quality: $("#diet_quality").value,
      processed_meat_freq: $("#processed_meat_freq").value,
      sun_exposure: $("#sun_exposure").value,
      sunburns_history: Number($("#sunburns_history").value),
      fair_skin: $("#fair_skin").checked,
      occupational_hazards: getCheckedValues("occupational"),
      infections: getCheckedValues("infections"),
      vaccinations: getCheckedValues("vaccinations"),
      family_history: getCheckedValues("family_history"),
      genetic_mutations: getCheckedValues("genetic_mutations"),
      symptoms: getCheckedValues("symptoms"),
      up_to_date_screenings: getCheckedValues("screenings"),
      biomarkers: {
        psa: $("#bio_psa").value,
        cea: $("#bio_cea").value,
        afp: $("#bio_afp").value,
        crp: $("#bio_crp").value,
      },
    };
  }

  function applyProfileToForm(p) {
    $("#age").value = p.age ?? 44;
    $("#sex").value = p.sex ?? "female";
    $("#height_cm").value = p.height_cm ?? 168;
    $("#weight_kg").value = p.weight_kg ?? 68;
    $("#smoking_status").value = p.smoking_status ?? "never";
    $("#pack_years").value = p.pack_years ?? 0;
    $("#alcohol_units_week").value = p.alcohol_units_week ?? 2;
    $("#exercise_minutes_week").value = p.exercise_minutes_week ?? 120;
    $("#diet_quality").value = p.diet_quality ?? "moderate";
    $("#processed_meat_freq").value = p.processed_meat_freq ?? "occasional";
    $("#sun_exposure").value = p.sun_exposure ?? "moderate";
    $("#sunburns_history").value = p.sunburns_history ?? 1;
    $("#fair_skin").checked = Boolean(p.fair_skin);

    setCheckedValues("occupational", p.occupational_hazards || []);
    setCheckedValues("infections", p.infections || []);
    setCheckedValues("vaccinations", p.vaccinations || []);
    setCheckedValues("family_history", p.family_history || []);
    setCheckedValues("genetic_mutations", p.genetic_mutations || []);
    setCheckedValues("symptoms", p.symptoms || []);
    setCheckedValues("screenings", p.up_to_date_screenings || []);

    const bio = p.biomarkers || {};
    $("#bio_psa").value = bio.psa ?? "";
    $("#bio_cea").value = bio.cea ?? "";
    $("#bio_afp").value = bio.afp ?? "";
    $("#bio_crp").value = bio.crp ?? "";
    updateLiveChips();
  }

  const PANE_TITLES = [
    "Biometrics",
    "Lifestyle & Env",
    "Infections & Vax",
    "Family & Genes",
    "Symptoms & Labs",
  ];

  function setFormPane(index) {
    STATE.activePaneIndex = Math.max(0, Math.min(PANES.length - 1, index));
    const targetId = PANES[STATE.activePaneIndex];
    $$(".form-tab").forEach((t, i) => t.classList.toggle("active", i === STATE.activePaneIndex));
    $$(".form-pane").forEach((p) => p.classList.toggle("active", p.id === targetId));
    const lbl = $("#formStepLabel");
    const fill = $("#formStepFill");
    if (lbl) lbl.textContent = `Step ${STATE.activePaneIndex + 1} of ${PANES.length} · ${PANE_TITLES[STATE.activePaneIndex]}`;
    if (fill) fill.style.width = `${((STATE.activePaneIndex + 1) / PANES.length) * 100}%`;
  }

  /* ---------- Client-Side Fallback Prediction (if backend unavailable) ---------- */
  function clientFallbackPredict(p) {
    let score = 12 + Math.max(0, (p.age - 30) * 0.4);
    if (p.smoking_status === "current") score += 16 + p.pack_years * 0.4;
    if (p.smoking_status === "former") score += 6 + p.pack_years * 0.2;
    if (p.bmi >= 30) score += 8;
    if (p.alcohol_units_week >= 14) score += 7;
    if (p.exercise_minutes_week >= 150) score -= 5;
    if ((p.genetic_mutations || []).length) score += 15;
    if ((p.symptoms || []).length) score += p.symptoms.length * 10;
    score = Math.max(5, Math.min(95, Number(score.toFixed(1))));
    return {
      overall_risk_index: score,
      risk_tier: score >= 68 ? "High Priority" : score >= 45 ? "Elevated" : score >= 24 ? "Moderate" : "Low",
      relative_risk_multiplier: Number((0.6 + score / 35).toFixed(2)),
      triage_level: (p.symptoms || []).length ? "Prompt Diagnostic Evaluation Recommended" : "Routine Prevention",
      triage_summary: "Computed via local fallback scorer. Start server.py for full multi-layer ensemble.",
      triage_flags: p.symptoms || [],
      bmi: p.bmi,
      cancer_breakdown: (STATE.knowledge.cancer_types || []).slice(0, 6).map((c) => ({
        id: c.id,
        name: c.name,
        score: Math.min(90, Math.round(score * 0.75)),
        tier: score >= 50 ? "Elevated" : "Low",
        drivers: ["Baseline risk estimate"],
        screening: c.screening,
      })),
      feature_attributions: [],
      interaction_alerts: [],
      prevention_recommendations: [],
      screening_checklist: [],
    };
  }

  /* ---------- API Calls & Rendering ---------- */
  let predictTimer = null;
  let feedbackTimer = null;

  function schedulePredict(immediate = false, userTriggered = false) {
    clearTimeout(predictTimer);
    if (immediate) {
      return runPrediction(userTriggered);
    }
    predictTimer = setTimeout(() => runPrediction(false), 160);
    return Promise.resolve();
  }

  function showPredictFeedback(message = "Prediction Updated") {
    const fb = $("#predictFeedback");
    if (fb) {
      fb.textContent = message;
      fb.classList.add("visible");
      clearTimeout(feedbackTimer);
      feedbackTimer = setTimeout(() => fb.classList.remove("visible"), 2600);
    }
    const timeEl = $("#lastPredictedTime");
    if (timeEl) {
      timeEl.textContent = `Last analyzed at ${new Date().toLocaleTimeString()}`;
    }
    const gaugeCard = $("#gaugeResultsCard");
    if (gaugeCard) {
      gaugeCard.classList.remove("pulse-highlight");
      void gaugeCard.offsetWidth;
      gaugeCard.classList.add("pulse-highlight");
    }
  }

  async function runPrediction(userTriggered = false) {
    const btn = $("#runPredictBtn");
    if (userTriggered && btn) {
      btn.disabled = true;
      btn.textContent = "Running Ensemble...";
    }
    const profile = readFormProfile();
    try {
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(profile),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      STATE.apiConnected = true;
      $("#engineStatusText").textContent = "Live Assessment";
      renderPredictionResults(data);
      if ($("#view-prevention").classList.contains("active")) {
        runSimulation();
      }
      if (userTriggered) {
        showPredictFeedback("Ensemble Updated ✓");
        if (window.innerWidth < 1024 && $("#gaugeResultsCard")) {
          $("#gaugeResultsCard").scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
    } catch {
      STATE.apiConnected = false;
      $("#engineStatusText").textContent = "Local Mode";
      const fallback = clientFallbackPredict(profile);
      renderPredictionResults(fallback);
      if (userTriggered) {
        showPredictFeedback("Local Estimate Updated ✓");
      }
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.textContent = "Run Ensemble Prediction";
      }
    }
  }

  function renderRadarChart(breakdown) {
    const wrap = $("#radarChartWrap");
    if (!wrap) return;
    const items = (breakdown || []).slice(0, 7);
    if (items.length < 3) {
      wrap.innerHTML = "";
      return;
    }
    const cx = 190;
    const cy = 132;
    const maxR = 72;
    const n = items.length;
    const rings = [25, 50, 75, 100];

    const ringPolys = rings
      .map((pct) => {
        const r = (maxR * pct) / 100;
        const pts = items
          .map((_, idx) => {
            const a = -Math.PI / 2 + (2 * Math.PI * idx) / n;
            return `${(cx + r * Math.cos(a)).toFixed(1)},${(cy + r * Math.sin(a)).toFixed(1)}`;
          })
          .join(" ");
        return `<polygon points="${pts}" fill="none" stroke="var(--border)" stroke-width="1" />`;
      })
      .join("");

    const axesAndLabels = items
      .map((item, idx) => {
        const a = -Math.PI / 2 + (2 * Math.PI * idx) / n;
        const x2 = cx + maxR * Math.cos(a);
        const y2 = cy + maxR * Math.sin(a);
        const lx = cx + (maxR + 12) * Math.cos(a);
        const ly = cy + (maxR + 15) * Math.sin(a);
        const anchor = Math.abs(Math.cos(a)) < 0.2 ? "middle" : Math.cos(a) > 0 ? "start" : "end";
        const shortName = item.id.toUpperCase();
        return `
          <line x1="${cx}" y1="${cy}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="var(--border)" stroke-width="1" />
          <text x="${lx.toFixed(1)}" y="${(ly + 3).toFixed(1)}" text-anchor="${anchor}" font-size="9.5" font-weight="700" fill="var(--text-muted)">${escapeHtml(shortName)} ${Math.round(item.score)}%</text>
        `;
      })
      .join("");

    const dataPoints = items
      .map((item, idx) => {
        const a = -Math.PI / 2 + (2 * Math.PI * idx) / n;
        const r = (maxR * Math.min(100, Math.max(4, item.score))) / 100;
        return [cx + r * Math.cos(a), cy + r * Math.sin(a)];
      });

    const dataPoly = dataPoints.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    const dots = dataPoints
      .map(([x, y], i) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.8" fill="${scoreColor(items[i].score)}" stroke="var(--bg-elevated)" stroke-width="1.5" />`)
      .join("");

    wrap.innerHTML = `
      <svg viewBox="0 0 380 264" width="380" height="264" role="img" aria-label="Multi-cancer risk radar chart">
        ${ringPolys}
        ${axesAndLabels}
        <polygon points="${dataPoly}" fill="rgba(14, 165, 233, 0.22)" stroke="var(--primary)" stroke-width="2.2" />
        ${dots}
      </svg>
    `;
  }

  function renderOrganMap(breakdown) {
    const wrap = $("#organMapWrap");
    if (!wrap) return;
    const scoreMap = Object.fromEntries((breakdown || []).map((c) => [c.id, c]));
    const pelvicNode = scoreMap.cervical
      ? { id: "cervical", label: "Cervical", x: 90, y: 268 }
      : { id: "prostate", label: "Prostate", x: 90, y: 268 };
    const nodes = [
      { id: "oral", label: "Oral / Head", x: 190, y: 34 },
      { id: "lung", label: "Lungs", x: 90, y: 94 },
      { id: "breast", label: "Breast", x: 290, y: 94 },
      { id: "liver", label: "Liver", x: 90, y: 152 },
      { id: "stomach", label: "Stomach", x: 290, y: 152 },
      { id: "pancreatic", label: "Pancreas", x: 90, y: 210 },
      { id: "colorectal", label: "Colorectal", x: 290, y: 210 },
      pelvicNode,
      { id: "melanoma", label: "Skin / UV", x: 290, y: 268 },
    ];

    const pills = nodes
      .filter((n) => scoreMap[n.id])
      .map((n) => {
        const item = scoreMap[n.id];
        const col = scoreColor(item.score);
        return `
          <g class="organ-node" data-organ-jump="${escapeHtml(n.id)}" role="button" tabindex="0" aria-label="${escapeHtml(n.label)} ${item.score.toFixed(1)} percent">
            <rect x="${n.x - 78}" y="${n.y - 21}" width="156" height="42" rx="12" fill="var(--bg-subtle)" stroke="${col}" stroke-width="2" />
            <circle cx="${n.x - 61}" cy="${n.y}" r="5.2" fill="${col}" />
            <text x="${n.x - 50}" y="${n.y - 3}" font-size="10" font-weight="700" fill="var(--text)">${escapeHtml(n.label)}</text>
            <text x="${n.x - 50}" y="${n.y + 11}" font-size="9" font-weight="700" fill="${col}">${item.score.toFixed(1)}% · ${escapeHtml(item.tier)}</text>
          </g>
        `;
      })
      .join("");

    wrap.innerHTML = `
      <svg viewBox="0 0 380 304" width="380" height="304" role="img" aria-label="Interactive organ risk heatmap">
        <path d="M190 14 C210 14 222 28 222 46 C222 58 214 68 206 74 L244 92 C258 100 264 116 264 138 L264 236 C264 256 250 268 232 268 L148 268 C130 268 116 256 116 236 L116 138 C116 116 122 100 136 92 L174 74 C166 68 158 58 158 46 C158 28 170 14 190 14 Z" fill="none" stroke="var(--border)" stroke-width="1.5" stroke-dasharray="4 4" />
        ${pills}
      </svg>
    `;

    wrap.querySelectorAll("[data-organ-jump]").forEach((el) => {
      const go = () => {
        STATE.selectedCancerId = el.getAttribute("data-organ-jump");
        renderCancerDetail();
        renderCancerExplorerList();
        switchView("cancers");
      };
      el.addEventListener("click", go);
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          go();
        }
      });
    });
  }

  function renderPredictionResults(res) {
    STATE.lastPrediction = res;
    const score = res.overall_risk_index ?? 0;
    const clamped = Math.min(100, Math.max(0, score));
    const arcTotal = 251.3;
    const offset = arcTotal - (arcTotal * clamped) / 100;

    $("#gaugeArc").style.transition = "stroke-dashoffset 0.55s ease";
    $("#gaugeArc").setAttribute("stroke-dashoffset", offset.toFixed(1));

    const knob = $("#gaugeKnob");
    if (knob) {
      const theta = Math.PI * (1 - clamped / 100);
      const kx = 110 + 80 * Math.cos(theta);
      const ky = 112 - 80 * Math.sin(theta);
      knob.setAttribute("cx", kx.toFixed(1));
      knob.setAttribute("cy", ky.toFixed(1));
      knob.setAttribute("stroke", scoreColor(clamped));
    }

    $("#overallScoreVal").textContent = score.toFixed(1);

    const ctxPill = $("#chatContextPill");
    if (ctxPill) {
      ctxPill.textContent = `Profile: ${score.toFixed(1)}/100 · ${res.risk_tier}`;
    }

    // Telemetry strip updates
    const topItem = res.cancer_breakdown?.[0];
    const upsidePts = (res.prevention_recommendations || []).reduce((acc, r) => acc + (Number(r.impact_pts) || 0), 0);
    const flagsCount = (res.triage_flags || []).length;
    if ($("#teleRiskIndex")) {
      $("#teleRiskIndex").textContent = `${score.toFixed(1)} / 100`;
      $("#teleRiskIndex").style.color = scoreColor(clamped);
      $("#teleRiskTier").textContent = `${res.risk_tier} · ${res.relative_risk_multiplier}x Baseline`;
      $("#teleTopCancer").textContent = topItem ? topItem.id.toUpperCase() : "--";
      $("#teleTopScore").textContent = topItem ? `${topItem.score.toFixed(1)}% (${topItem.tier})` : "--";
      $("#teleUpside").textContent = upsidePts > 0 ? `-${Math.min(45, upsidePts).toFixed(1)} pts` : "Optimal";
      $("#teleTriage").textContent = flagsCount > 0 ? "Prompt Review" : "Routine";
      $("#teleTriage").style.color = flagsCount > 0 ? "var(--danger)" : "var(--success)";
      $("#teleFlagsSub").textContent = `${flagsCount} active triage flag${flagsCount === 1 ? "" : "s"}`;
    }

    const badge = $("#overallTierBadge");
    badge.className = `tier-badge ${tierClass(res.risk_tier)}`;
    badge.textContent = res.risk_tier;

    $("#relativeRiskTag").textContent = `${res.relative_risk_multiplier}x Baseline Risk`;
    $("#kpiBmi").textContent = res.bmi;
    $("#kpiTopCancer").textContent = res.cancer_breakdown?.[0]?.id?.toUpperCase() || "--";
    $("#kpiFlags").textContent = (res.triage_flags || []).length;

    const triageBox = $("#triageBox");
    triageBox.classList.toggle("urgent", (res.triage_flags || []).length > 0);
    $("#triageLevel").textContent = res.triage_level;
    $("#triageSummary").textContent = res.triage_summary;

    // Interaction alerts
    const alerts = res.interaction_alerts || [];
    const interCard = $("#interactionsCard");
    if (alerts.length > 0) {
      interCard.style.display = "block";
      $("#interactionsList").innerHTML = alerts
        .map(
          (a) => `
          <div class="alert-item ${a.severity === "critical" ? "critical" : ""}">
            <strong>${escapeHtml(a.title)}</strong>
            <div style="margin-top:0.2rem; color:var(--text-muted);">${escapeHtml(a.detail)}</div>
          </div>`
        )
        .join("");
    } else {
      interCard.style.display = "none";
    }

    // Cancer Breakdown + Radar + Organ Heatmap
    renderRadarChart(res.cancer_breakdown || []);
    renderOrganMap(res.cancer_breakdown || []);
    $("#cancerBreakdownList").innerHTML = (res.cancer_breakdown || [])
      .map(
        (c) => `
        <div class="bar-row">
          <div class="bar-row-head">
            <span><strong>${escapeHtml(c.name)}</strong> <span class="tier-badge ${tierClass(c.tier)}" style="padding:0.1rem 0.5rem; font-size:0.7rem;">${escapeHtml(c.tier)}</span></span>
            <strong>${c.score.toFixed(1)}%</strong>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${Math.min(100, c.score)}%; background:${scoreColor(c.score)};"></div>
          </div>
          <div class="bar-sub">
            <span>Drivers: ${escapeHtml((c.drivers || []).join(" · "))}</span>
            <span>
              <button type="button" class="link-btn" data-jump-cancer="${escapeHtml(c.id)}">How it comes</button> ·
              <button type="button" class="link-btn" data-jump-treat="${escapeHtml(c.id)}">Treatments</button>
            </span>
          </div>
        </div>`
      )
      .join("");

    $$("[data-jump-cancer]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.selectedCancerId = btn.dataset.jumpCancer;
        renderCancerDetail();
        renderCancerExplorerList();
        switchView("cancers");
      })
    );
    $$("[data-jump-treat]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.selectedTreatmentCancerId = btn.dataset.jumpTreat;
        $("#treatmentCancerSelect").value = STATE.selectedTreatmentCancerId;
        renderTreatmentPathway();
        switchView("treatments");
      })
    );

    // XAI Attributions
    const xai = res.feature_attributions || [];
    const maxAbsXai = Math.max(10, ...xai.map((it) => Math.abs(it.points || 0)));
    $("#xaiList").innerHTML = xai.length
      ? xai
          .slice(0, 10)
          .map((item) => {
            const sign = item.points >= 0 ? "+" : "";
            const cls = item.points >= 0 ? "pos" : "neg";
            const pct = Math.min(100, Math.max(8, (Math.abs(item.points) / maxAbsXai) * 100));
            return `
            <div class="xai-item">
              <div>
                <strong>${escapeHtml(item.label)}</strong> <span class="tag">${escapeHtml(item.category)}</span>
                <div style="font-size:0.77rem; color:var(--text-soft); margin-top:0.15rem;">${escapeHtml(item.detail)}</div>
                <div class="xai-bar-track"><div class="xai-bar-fill ${cls}" style="width:${pct.toFixed(0)}%;"></div></div>
              </div>
              <div class="xai-pts ${cls}">${sign}${item.points.toFixed(1)} pts</div>
            </div>`;
          })
          .join("")
      : `<p class="card-subtitle">No significant modifiers beyond baseline.</p>`;

    const optPath = res.optimal_action_path || [];
    if ($("#optimalPathBox")) {
      $("#optimalPathBox").innerHTML = optPath.length
        ? `<div class="triage-box" style="margin-top:0; margin-bottom:0.85rem; border-left-color:var(--success);">
            <strong>AI Optimal Risk-Reduction Path (Greedy Counterfactual Optimizer)</strong>
            <div style="margin-top:0.35rem; display:grid; gap:0.32rem;">
              ${optPath
                .map(
                  (step, idx) =>
                    `<div style="font-size:0.82rem;"><strong>Step ${idx + 1}:</strong> ${escapeHtml(step.label)} <span class="xai-pts neg">(-${step.delta_pts} pts -> ${step.projected_score})</span></div>`
                )
                .join("")}
            </div>
          </div>`
        : "";
    }

    // Screenings & Prevention
    const scr = res.screening_checklist || [];
    $("#screeningChecklist").innerHTML = scr.length
      ? `<div style="font-size:0.84rem; font-weight:700; margin-bottom:0.45rem;">Recommended Screenings for Your Profile</div>` +
        scr
          .map(
            (s) => `
          <div class="xai-item">
            <div><strong>${escapeHtml(s.cancer)}:</strong> ${escapeHtml(s.action)}</div>
            <span class="tag">${escapeHtml(s.priority)}</span>
          </div>`
          )
          .join("")
      : `<div class="xai-item"><div>No age/risk-triggered screenings currently overdue—continue routine annual wellness visits.</div></div>`;

    const recs = res.prevention_recommendations || [];
    $("#preventionRecs").innerHTML = recs.length
      ? `<div style="font-size:0.84rem; font-weight:700; margin-bottom:0.45rem;">Top Quantified Prevention Actions</div>` +
        recs
          .map(
            (r) => `
          <div class="xai-item">
            <div>
              <strong>${escapeHtml(r.title)}</strong>
              <div style="font-size:0.77rem; color:var(--text-soft);">${escapeHtml(r.detail)}</div>
            </div>
            <div class="xai-pts neg">-${r.impact_pts} pts</div>
          </div>`
          )
          .join("")
      : "";
  }

  /* ---------- What-If Prevention Simulator ---------- */
  async function runSimulation() {
    const profile = readFormProfile();
    const modifications = {};
    $$(".sim-toggle").forEach((el) => {
      if (el.checked) modifications[el.value] = true;
    });

    try {
      const res = await fetch("/api/simulate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profile, modifications }),
      });
      if (!res.ok) throw new Error("Sim API failed");
      const data = await res.json();
      $("#simBaseScore").textContent = data.baseline_score.toFixed(1);
      $("#simBaseTier").textContent = data.baseline_tier;
      $("#simNewScore").textContent = data.simulated_score.toFixed(1);
      $("#simDeltaBadge").textContent = `-${Math.max(0, data.score_reduction).toFixed(1)} pts (${data.simulated_tier})`;
      if ($("#simBaseBar")) {
        $("#simBaseBar").style.width = `${Math.min(100, Math.max(4, data.baseline_score))}%`;
        $("#simBaseBar").style.background = scoreColor(data.baseline_score);
      }
      if ($("#simNewBar")) {
        $("#simNewBar").style.width = `${Math.min(100, Math.max(4, data.simulated_score))}%`;
        $("#simNewBar").style.background = scoreColor(data.simulated_score);
      }
    } catch {
      const base = STATE.lastPrediction?.overall_risk_index ?? 25;
      const count = Object.keys(modifications).length;
      const simScore = Math.max(5, Number((base - count * 4.5).toFixed(1)));
      $("#simBaseScore").textContent = base.toFixed(1);
      $("#simNewScore").textContent = simScore.toFixed(1);
      $("#simDeltaBadge").textContent = `-${(base - simScore).toFixed(1)} pts`;
      if ($("#simBaseBar")) $("#simBaseBar").style.width = `${Math.min(100, base)}%`;
      if ($("#simNewBar")) $("#simNewBar").style.width = `${Math.min(100, simScore)}%`;
    }
  }

  /* ---------- Cancer Types & How They Commonly Come ---------- */
  function getFilteredCancers() {
    const q = ($("#cancerSearchInput").value || "").trim().toLowerCase();
    const cat = $("#cancerCategoryFilter").value;
    return (STATE.knowledge.cancer_types || []).filter((c) => {
      if (cat !== "all" && c.category !== cat) return false;
      if (!q) return true;
      const hay = [
        c.name,
        c.summary,
        c.system,
        ...(c.common_causes || []),
        ...(c.symptoms || []),
        ...(c.biomarkers || []),
        ...(c.how_it_comes || []).map((s) => `${s.step} ${s.detail}`),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }

  function renderCancerExplorerList() {
    const list = getFilteredCancers();
    if (!list.some((c) => c.id === STATE.selectedCancerId) && list.length > 0) {
      STATE.selectedCancerId = list[0].id;
    }
    $("#cancerExplorerList").innerHTML = list.length
      ? list
          .map(
            (c) => `
          <button type="button" class="cancer-list-card ${c.id === STATE.selectedCancerId ? "active" : ""}" data-cid="${escapeHtml(c.id)}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem;">
              <strong>${escapeHtml(c.name)}</strong>
              <span class="tag">${escapeHtml(c.category)}</span>
            </div>
            <div style="font-size:0.78rem; color:var(--text-soft); margin-top:0.25rem;">System: ${escapeHtml(c.system)}</div>
          </button>`
          )
          .join("")
      : `<div class="card">No matching cancers found. Try clearing your search filter.</div>`;

    $$("[data-cid]").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.selectedCancerId = btn.dataset.cid;
        renderCancerExplorerList();
        renderCancerDetail();
      })
    );
  }

  function renderCancerDetail() {
    const cancer = (STATE.knowledge.cancer_types || []).find((c) => c.id === STATE.selectedCancerId);
    if (!cancer) return;

    $("#cancerDetailCard").innerHTML = `
      <div class="card-header" style="flex-wrap:wrap;">
        <div>
          <span class="tag">${escapeHtml(cancer.category)} · ${escapeHtml(cancer.system)}</span>
          <h2 class="card-title" style="font-size:1.3rem; margin-top:0.35rem;">${escapeHtml(cancer.name)}</h2>
        </div>
        <button type="button" class="btn btn-primary btn-sm" id="detailToTreatBtn">View Treatment Suggestions →</button>
      </div>
      <p style="margin-top:0; color:var(--text-muted); font-size:0.92rem;">${escapeHtml(cancer.summary)}</p>

      <h3 style="margin:1.1rem 0 0.4rem; font-size:1rem;">How It Commonly Develops (Pathogenesis)</h3>
      <div class="step-list">
        ${(cancer.how_it_comes || [])
          .map(
            (s) => `
          <div class="step-card">
            <h4>${escapeHtml(s.step)}</h4>
            <p>${escapeHtml(s.detail)}</p>
          </div>`
          )
          .join("")}
      </div>

      <div class="two-col">
        <div>
          <h4 style="margin:0 0 0.35rem;">Common Causes &amp; Risk Factors</h4>
          <ul class="bullet-list">
            ${(cancer.common_causes || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("")}
          </ul>
        </div>
        <div>
          <h4 style="margin:0 0 0.35rem;">Common Warning Symptoms</h4>
          <ul class="bullet-list">
            ${(cancer.symptoms || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("")}
          </ul>
        </div>
      </div>

      <div class="triage-box" style="margin-top:1rem;">
        <strong>Screening &amp; Early Detection:</strong> ${escapeHtml(cancer.screening)}
      </div>

      <div style="margin-top:0.9rem;">
        <strong style="font-size:0.84rem;">Key Diagnostic &amp; Precision Biomarkers:</strong>
        <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-top:0.4rem;">
          ${(cancer.biomarkers || []).map((b) => `<span class="tag">${escapeHtml(b)}</span>`).join("")}
        </div>
      </div>
    `;

    $("#detailToTreatBtn").addEventListener("click", () => {
      STATE.selectedTreatmentCancerId = cancer.id;
      $("#treatmentCancerSelect").value = cancer.id;
      renderTreatmentPathway();
      switchView("treatments");
    });
  }

  /* ---------- Prevention View ---------- */
  function renderPreventionView() {
    const pillars = STATE.knowledge.prevention?.primary || [];
    $("#preventionPillarsGrid").innerHTML = pillars
      .map(
        (p) => `
      <div class="card">
        <span class="tag" style="background:var(--success-soft); color:var(--success);">${escapeHtml(p.impact)}</span>
        <h3 class="card-title" style="margin-top:0.5rem;">${escapeHtml(p.title)}</h3>
        <p style="font-size:0.84rem; color:var(--text-muted); margin:0.45rem 0;">${escapeHtml(p.mechanism)}</p>
        <ul class="bullet-list">
          ${(p.actions || []).map((a) => `<li>${escapeHtml(a)}</li>`).join("")}
        </ul>
      </div>`
      )
      .join("");

    const matrix = STATE.knowledge.prevention?.screening_schedule || [];
    $("#screeningMatrixBody").innerHTML = matrix
      .map(
        (row) => `
      <tr>
        <td data-label="Cancer Type"><strong>${escapeHtml(row.cancer)}</strong></td>
        <td data-label="Eligible Population">${escapeHtml(row.who)}</td>
        <td data-label="Recommended Test">${escapeHtml(row.test)}</td>
        <td data-label="Clinical Notes" style="color:var(--text-soft);">${escapeHtml(row.note)}</td>
      </tr>`
      )
      .join("");
  }

  /* ---------- Treatment Suggestions View ---------- */
  function renderTreatmentSelectors() {
    const cancers = STATE.knowledge.cancer_types || [];
    $("#treatmentCancerSelect").innerHTML = cancers
      .map((c) => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.name)}</option>`)
      .join("");
    $("#treatmentCancerSelect").value = STATE.selectedTreatmentCancerId;

    $("#treatmentModalitiesGrid").innerHTML = (STATE.knowledge.treatment_modalities || [])
      .map(
        (m) => `
      <div class="card">
        <h3 class="card-title">${escapeHtml(m.name)}</h3>
        <p style="font-size:0.84rem; color:var(--text-muted); margin:0.4rem 0;"><strong>Role:</strong> ${escapeHtml(m.role)}</p>
        <p style="font-size:0.82rem; color:var(--text-soft); margin:0.3rem 0;"><strong>Examples:</strong> ${escapeHtml(m.examples)}</p>
        <p style="font-size:0.82rem; color:var(--text-soft); margin:0.3rem 0 0;"><strong>Common Use:</strong> ${escapeHtml(m.when_used)}</p>
      </div>`
      )
      .join("");
  }

  function renderTreatmentPathway() {
    const cancer = (STATE.knowledge.cancer_types || []).find((c) => c.id === STATE.selectedTreatmentCancerId);
    if (!cancer) return;
    const stage = STATE.selectedTreatmentStage;
    const options = cancer.treatments?.[stage] || [];
    const stageLabels = {
      localized: "Localized Disease (Stage 0 / I / Early II)",
      locally_advanced: "Locally Advanced Disease (Stage II–III)",
      metastatic: "Metastatic / Systemic Disease (Stage IV)",
    };

    $("#treatmentPathwayContent").innerHTML = `
      <div class="triage-box" style="margin-bottom:0.9rem;">
        <strong>${escapeHtml(cancer.name)} — ${stageLabels[stage]}</strong>
        <div style="margin-top:0.25rem; color:var(--text-muted);">Before finalizing systemic therapy, oncology teams verify pathology and molecular markers: <strong>${escapeHtml((cancer.biomarkers || []).join(", "))}</strong>.</div>
      </div>
      <div class="step-list">
        ${options
          .map(
            (opt, idx) => `
          <div class="step-card" style="border-left-color:var(--primary);">
            <h4>Suggested Pathway Option ${idx + 1}</h4>
            <p>${escapeHtml(opt)}</p>
          </div>`
          )
          .join("")}
      </div>
      <div style="font-size:0.82rem; color:var(--text-soft);">
        <strong>Multidisciplinary Care Note:</strong> Optimal treatment often combines tumor board review (surgical, medical, and radiation oncology), genetic counseling, nutrition support, and palliative symptom management from diagnosis onward.
      </div>
    `;
  }

  /* ---------- PDF Report Export & Per-Module Printing ---------- */
  function buildClientFallbackPdf(profile, prediction) {
    const clean = (t) =>
      String(t ?? "")
        .replace(/[^\x20-\x7E]/g, "-")
        .replace(/\\/g, "\\\\")
        .replace(/\(/g, "\\(")
        .replace(/\)/g, "\\)");

    const lines = [
      "SV OncoPredict AI - Detailed Clinical Risk Report",
      `Generated: ${new Date().toLocaleString()}`,
      `Overall Risk Index: ${prediction.overall_risk_index}/100 (${prediction.risk_tier})`,
      `Relative Risk: ${prediction.relative_risk_multiplier}x Baseline | BMI: ${prediction.bmi}`,
      `Triage Guidance: ${prediction.triage_level}`,
      `Profile: Age ${profile.age}, Sex ${profile.sex}, Smoking ${profile.smoking_status} (${profile.pack_years} pk-yrs)`,
      "------------------------------------------------------------",
      "Cancer-Type Specific Breakdown:",
      ...(prediction.cancer_breakdown || []).map(
        (c) => `  * ${c.name}: ${c.score}% (${c.tier})`
      ),
      "------------------------------------------------------------",
      "Educational decision-support summary only; not a diagnosis.",
    ];

    let stream = "BT\n/F1 11 Tf\n48 790 Td\n15 TL\n";
    lines.forEach((ln, idx) => {
      stream += idx === 0 ? `(${clean(ln)}) Tj\n` : `T* (${clean(ln)}) Tj\n`;
    });
    stream += "ET";

    const objs = [
      "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
      "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
      "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n",
      "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
      `5 0 obj << /Length ${stream.length} >>\nstream\n${stream}\nendstream\nendobj\n`,
    ];

    let pdf = "%PDF-1.4\n";
    const offsets = [0];
    objs.forEach((o) => {
      offsets.push(pdf.length);
      pdf += o;
    });
    const xrefStart = pdf.length;
    pdf += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n`;
    offsets.slice(1).forEach((off) => {
      pdf += `${String(off).padStart(10, "0")} 00000 n \n`;
    });
    pdf += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF\n`;
    return new Blob([pdf], { type: "application/pdf" });
  }

  function triggerBlobDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  async function exportReport() {
    const exportBtn = $("#exportReportBtn");
    const prevLabel = exportBtn ? exportBtn.textContent : "Export PDF Report";
    if (exportBtn) {
      exportBtn.disabled = true;
      exportBtn.textContent = "Generating PDF...";
    }

    const profile = readFormProfile();
    const dateTag = new Date().toISOString().slice(0, 10);
    const filename = `SV-OncoPredict-Detailed-Report-${dateTag}.pdf`;

    try {
      const res = await fetch("/api/export-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profile }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const pdfBlob = await res.blob();
      triggerBlobDownload(pdfBlob, filename);
      showToast("Detailed PDF Report downloaded");
    } catch {
      const pred = STATE.lastPrediction || clientFallbackPredict(profile);
      const fallbackBlob = buildClientFallbackPdf(profile, pred);
      triggerBlobDownload(fallbackBlob, filename);
      showToast("PDF Report downloaded (Local)");
    } finally {
      if (exportBtn) {
        exportBtn.disabled = false;
        exportBtn.textContent = prevLabel;
      }
    }
  }

  function printModule(moduleName) {
    if (moduleName) {
      switchView(moduleName);
    }
    requestAnimationFrame(() => window.print());
  }

  /* ---------- Initialization ---------- */
  async function syncKnowledgeFromBackend() {
    try {
      const res = await fetch("/api/knowledge");
      if (res.ok) {
        const remote = await res.json();
        STATE.knowledge = { ...STATE.knowledge, ...remote };
      }
    } catch {
      // Retain window.ONCO_DATA seamlessly
    }
  }

  async function init() {
    initTheme();

    // Navigation pills & Mobile bottom dock
    $$(".nav-pill, .mobile-nav-item").forEach((btn) =>
      btn.addEventListener("click", () => switchView(btn.dataset.view))
    );

    $$(".viz-btn").forEach((btn) =>
      btn.addEventListener("click", () => {
        const mode = btn.dataset.viz;
        $$(".viz-btn").forEach((b) => b.classList.toggle("active", b === btn));
        const radar = $("#radarChartWrap");
        const organ = $("#organMapWrap");
        if (radar) radar.classList.toggle("collapsed", mode !== "radar");
        if (organ) organ.classList.toggle("collapsed", mode !== "organ");
      })
    );

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && $("#aiChatDrawer") && !$("#aiChatDrawer").hidden) {
        $("#aiChatDrawer").hidden = true;
      }
      if (
        e.key === "/" &&
        $("#view-cancers").classList.contains("active") &&
        document.activeElement?.tagName !== "INPUT"
      ) {
        e.preventDefault();
        $("#cancerSearchInput")?.focus();
      }
    });

    // Form step tabs
    $$(".form-tab").forEach((tab, idx) => tab.addEventListener("click", () => setFormPane(idx)));
    $("#prevPaneBtn").addEventListener("click", () => setFormPane(STATE.activePaneIndex - 1));
    $("#nextPaneBtn").addEventListener("click", () => setFormPane(STATE.activePaneIndex + 1));

    // Presets
    $$("[data-preset]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const preset = STATE.knowledge.presets?.[btn.dataset.preset];
        if (preset) {
          applyProfileToForm(preset);
          schedulePredict(true, true);
          showToast(`Loaded profile: ${btn.textContent.trim()}`);
        }
      })
    );

    $("#resetFormBtn").addEventListener("click", () => {
      applyProfileToForm({
        age: 40,
        sex: "female",
        height_cm: 168,
        weight_kg: 66,
        smoking_status: "never",
        pack_years: 0,
        alcohol_units_week: 1,
        exercise_minutes_week: 150,
        diet_quality: "moderate",
        processed_meat_freq: "occasional",
        sun_exposure: "moderate",
        sunburns_history: 1,
      });
      schedulePredict(true, true);
    });

    $("#riskForm").addEventListener("input", () => {
      updateLiveChips();
      schedulePredict(false, false);
    });
    $("#riskForm").addEventListener("change", () => {
      updateLiveChips();
      schedulePredict(true, false);
    });
    $("#riskForm").addEventListener("submit", (e) => {
      e.preventDefault();
      updateLiveChips();
      schedulePredict(true, true);
    });
    $("#runPredictBtn").addEventListener("click", (e) => {
      e.preventDefault();
      updateLiveChips();
      schedulePredict(true, true);
    });

    // Cancer Explorer
    $("#cancerSearchInput").addEventListener("input", renderCancerExplorerList);
    $("#cancerCategoryFilter").addEventListener("change", renderCancerExplorerList);
    renderCancerExplorerList();
    renderCancerDetail();

    // Prevention & Simulator
    renderPreventionView();
    $$(".sim-toggle").forEach((el) => el.addEventListener("change", runSimulation));

    // Treatments
    renderTreatmentSelectors();
    renderTreatmentPathway();
    $("#treatmentCancerSelect").addEventListener("change", (e) => {
      STATE.selectedTreatmentCancerId = e.target.value;
      renderTreatmentPathway();
    });
    $$(".stage-tab").forEach((btn) =>
      btn.addEventListener("click", () => {
        STATE.selectedTreatmentStage = btn.dataset.stage;
        $$(".stage-tab").forEach((t) => t.classList.toggle("active", t === btn));
        renderTreatmentPathway();
      })
    );

    // Export PDF & Per-Module Print
    $("#exportReportBtn").addEventListener("click", exportReport);
    $("#printReportBtn").addEventListener("click", () => printModule());
    $$("[data-print-module]").forEach((btn) =>
      btn.addEventListener("click", () => printModule(btn.dataset.printModule))
    );

    initChatAssistant();

    updateLiveChips();
    await syncKnowledgeFromBackend();
    renderCancerExplorerList();
    renderCancerDetail();
    renderPreventionView();
    renderTreatmentSelectors();
    renderTreatmentPathway();
    await runPrediction(false);
  }

  /* ---------- AI Oncology Chat Assistant ---------- */
  function formatChatMarkdown(raw) {
    const escaped = escapeHtml(raw || "");
    const lines = escaped.split(/\r?\n/);
    let html = "";
    let inList = false;
    for (const line of lines) {
      const trimmed = line.trim();
      const formatted = trimmed
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/_(.+?)_/g, "<em>$1</em>");
      if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
        if (!inList) {
          html += "<ul>";
          inList = true;
        }
        html += `<li>${formatted.slice(2)}</li>`;
      } else {
        if (inList) {
          html += "</ul>";
          inList = false;
        }
        if (trimmed) {
          html += `<p style="margin:0 0 0.45rem;">${formatted}</p>`;
        }
      }
    }
    if (inList) html += "</ul>";
    return html || escaped;
  }

  function initChatAssistant() {
    const drawer = $("#aiChatDrawer");
    const fab = $("#chatToggleBtn");
    const topBtn = $("#topChatBtn");
    const closeBtn = $("#chatCloseBtn");
    const clearBtn = $("#chatClearBtn");
    const form = $("#chatForm");
    const input = $("#chatInput");
    const msgBox = $("#chatMessages");
    const sugBox = $("#chatSuggestions");
    const sendBtn = $("#chatSendBtn");
    const modeBadge = $("#chatModeBadge");
    if (!drawer || !form) return;

    STATE.chatHistory = [
      {
        role: "assistant",
        text: "Hello! I'm your **SV OncoPredict AI Assistant**. Ask me about your current risk score, how specific cancers develop, screenings, prevention, or treatment pathways.",
      },
    ];
    let currentSuggestions = [
      "Explain my current risk score",
      "Generate doctor visit questions",
      "How does lung cancer develop?",
      "How can I lower my risk?",
    ];

    let isThinking = false;
    let streamTimer = null;

    function renderMessages() {
      const bubbles = STATE.chatHistory
        .map((m) => {
          const content = m.role === "assistant" ? formatChatMarkdown(m.text) : escapeHtml(m.text);
          return `<div class="chat-bubble ${m.role === "user" ? "user" : "assistant"}">${content}</div>`;
        })
        .join("");
      const thinkingHtml = isThinking
        ? `<div class="chat-bubble assistant" aria-label="AI thinking"><div class="typing-dots"><span></span><span></span><span></span></div></div>`
        : "";
      msgBox.innerHTML = bubbles + thinkingHtml;
      msgBox.scrollTop = msgBox.scrollHeight;
    }

    function streamAssistantReply(fullText) {
      clearInterval(streamTimer);
      const words = String(fullText || "").split(/(\s+)/);
      if (words.length <= 8) {
        STATE.chatHistory.push({ role: "assistant", text: fullText });
        renderMessages();
        return;
      }
      STATE.chatHistory.push({ role: "assistant", text: "" });
      const idx = STATE.chatHistory.length - 1;
      let cursor = 0;
      const chunkSize = Math.max(2, Math.ceil(words.length / 26));
      streamTimer = setInterval(() => {
        cursor = Math.min(words.length, cursor + chunkSize);
        STATE.chatHistory[idx].text = words.slice(0, cursor).join("");
        renderMessages();
        if (cursor >= words.length) {
          clearInterval(streamTimer);
        }
      }, 24);
    }

    function renderSuggestions() {
      sugBox.innerHTML = currentSuggestions
        .map((s) => `<button type="button" class="chat-chip">${escapeHtml(s)}</button>`)
        .join("");
      sugBox.querySelectorAll(".chat-chip").forEach((chip) => {
        chip.addEventListener("click", () => sendMessage(chip.textContent));
      });
    }

    function setOpen(open) {
      drawer.hidden = !open;
      if (fab) fab.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) {
        renderMessages();
        renderSuggestions();
        setTimeout(() => input.focus(), 60);
      }
    }

    async function sendMessage(text) {
      const clean = String(text || "").trim();
      if (!clean) return;
      clearInterval(streamTimer);
      STATE.chatHistory.push({ role: "user", text: clean });
      input.value = "";
      isThinking = true;
      renderMessages();

      sendBtn.disabled = true;
      sendBtn.textContent = "...";
      const profile = readFormProfile();
      let replyText = "";

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message: clean,
            history: STATE.chatHistory.slice(0, -1).slice(-8),
            profile,
          }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        replyText = data.reply || "No reply returned.";
        if (modeBadge) {
          modeBadge.textContent = data.mode === "gemini" ? `Gemini AI (${data.model})` : "SV OncoPredict AI";
        }
        if (Array.isArray(data.suggestions) && data.suggestions.length) {
          currentSuggestions = data.suggestions;
        }
      } catch {
        const pred = STATE.lastPrediction || clientFallbackPredict(profile);
        replyText = `Your current Risk Index is **${pred.overall_risk_index}/100 (${pred.risk_tier})**. Ask about any cancer type, symptoms, prevention, or treatment for a brief breakdown.`;
      } finally {
        isThinking = false;
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
        renderSuggestions();
        streamAssistantReply(replyText);
      }
    }

    if (fab) fab.addEventListener("click", () => setOpen(drawer.hidden));
    if (topBtn) topBtn.addEventListener("click", () => setOpen(true));
    if ($("#askDoctorQuestionsBtn")) {
      $("#askDoctorQuestionsBtn").addEventListener("click", () => {
        setOpen(true);
        sendMessage("Generate doctor visit questions for my profile");
      });
    }
    if (closeBtn) closeBtn.addEventListener("click", () => setOpen(false));
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        STATE.chatHistory = [
          {
            role: "assistant",
            text: "Conversation cleared. Ask me anything about your risk assessment, cancer causes, prevention, or treatments.",
          },
        ];
        renderMessages();
      });
    }
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      sendMessage(input.value);
    });

    renderMessages();
    renderSuggestions();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
