// --- Latest Analysis Persistence ---
async function loadLatestAnalysis(roleId = selectedRoleId) {
  try {
    const res = await apiFetch(`${API_BASE}/analysis/latest?job_role_id=${roleId}`);
    if (res.ok) {
      const data = await res.json();
      renderAnalysisResults(data);
    }
  } catch (e) {
    // Silent fail if no prior analysis run
  }
}


// --- 3. Gap Analysis Engine ---
async function handleRunAnalysis(silent = false) {
  const btn = document.getElementById("btnRunAnalysis");
  const methodSelect = document.getElementById("analysisMethodSelect");
  const selectedMethod = methodSelect ? methodSelect.value : "Rule-Based Baseline";

  if (!silent && btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin mr-2"></i> Menganalisis...`;
  }

  try {
    const res = await apiFetch(`${API_BASE}/analysis/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_role_id: selectedRoleId, method_name: selectedMethod })
    });

    if (!res.ok) throw new Error("Gagal mengeksekusi analisis.");
    const data = await res.json();

    renderAnalysisResults(data);
    if (!silent) {
      showAlert(`Analisis kesenjangan berhasil dijalankan (${data.method_name})!`, "success");
    }

  } catch (err) {
    if (!silent) {
      showAlert(err.message, "error");
    }
  } finally {
    if (!silent && btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fa-solid fa-bolt mr-2"></i> Jalankan Analisis`;
    }
  }
}

function renderAnalysisResults(data) {
  latestAnalysisData = data;
  document.getElementById("analysisEmptyState").classList.add("hidden");
  
  const toolbar = document.getElementById("analysisToolbar");
  if (toolbar) toolbar.classList.remove("hidden");

  document.getElementById("scoreCardsContainer").classList.remove("hidden");
  document.getElementById("analysisDetailsSection").classList.remove("hidden");

  // Numeric Scores with Smooth Count-Up
  const totalReq = data.details ? data.details.length : 0;
  animateCounter(document.getElementById("simpleScore"), data.simple_coverage_score, "%");
  document.getElementById("simpleScoreSub").textContent = `${data.total_matched_skills} dari ${totalReq} Keahlian Cocok`;

  // Progress Delta Badges (Simple & Weighted)
  const renderDeltaBadge = (elId, deltaVal, darkCard = false) => {
    const el = document.getElementById(elId);
    if (!el) return;
    if (deltaVal === null || deltaVal === undefined || Math.abs(deltaVal) < 0.01) {
      el.classList.add("hidden");
      return;
    }
    const isPositive = deltaVal > 0;
    const sign = isPositive ? "+" : "";
    const arrow = isPositive ? "↑" : "↓";
    el.textContent = `${arrow} ${sign}${deltaVal}%`;
    el.className = isPositive
      ? (darkCard ? "text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-400/40" : "text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200")
      : (darkCard ? "text-[11px] font-bold px-2 py-0.5 rounded-full bg-rose-500/20 text-rose-300 border border-rose-400/40" : "text-[11px] font-bold px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 border border-rose-200");
  };
  renderDeltaBadge("simpleDeltaBadge", data.simple_delta, false);
  renderDeltaBadge("weightedDeltaBadge", data.weighted_delta, true);

  // Update Simple Coverage Progress Bar
  const simpleBar = document.getElementById("simpleProgressBar");
  if (simpleBar) {
    simpleBar.style.width = `${Math.min(Math.max(data.simple_coverage_score, 0), 100)}%`;
  }

  animateCounter(document.getElementById("weightedScore"), data.weighted_coverage_score, "%");

  // Circular Gauge Stroke Update
  const svgGauge = document.getElementById("svgGaugeBar");
  if (svgGauge) {
    const pct = Math.min(Math.max(data.weighted_coverage_score, 0), 100);
    svgGauge.setAttribute("stroke-dasharray", `${pct}, 100`);
    if (pct >= 85) svgGauge.setAttribute("stroke", "#10b981");
    else if (pct >= 60) svgGauge.setAttribute("stroke", "#8b5cf6");
    else if (pct >= 35) svgGauge.setAttribute("stroke", "#f59e0b");
    else svgGauge.setAttribute("stroke", "#f43f5e");
  }

  // Dynamic Readiness Tier Badge
  const badgeEl = document.getElementById("readinessBadge");
  if (badgeEl) {
    const pct = data.weighted_coverage_score;
    if (pct >= 85) {
      badgeEl.textContent = "Siap Wawancara / Magang Penuh";
      badgeEl.className = "mt-2.5 inline-flex items-center text-[10px] font-bold px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 shadow-xs readiness-celebrate";
    } else if (pct >= 60) {
      badgeEl.textContent = "Kandidat Potensial (Progres Baik)";
      badgeEl.className = "mt-2.5 inline-flex items-center text-[10px] font-bold px-3 py-1 rounded-full bg-violet-500/30 text-violet-200 border border-violet-400/40 shadow-xs";
    } else if (pct >= 35) {
      badgeEl.textContent = "Perlu Penguatan Modul Inti";
      badgeEl.className = "mt-2.5 inline-flex items-center text-[10px] font-bold px-3 py-1 rounded-full bg-amber-500/20 text-amber-300 border border-amber-400/40 shadow-xs";
    } else {
      badgeEl.textContent = "Fondasi Belajar Awal";
      badgeEl.className = "mt-2.5 inline-flex items-center text-[10px] font-bold px-3 py-1 rounded-full bg-rose-500/20 text-rose-300 border border-rose-400/40 shadow-xs";
    }
  }

  // Calculate Cockpit Sub-Ratios dynamically (works for all roles and Custom JD)
  const mandTotal = data.details.filter(d => d.required_importance === "Mandatory").length;
  const prefTotal = data.details.filter(d => d.required_importance === "Preferred").length;
  const mandMatched = data.details.filter(d => d.required_importance === "Mandatory" && d.result_status === "Matched").length;
  const prefMatched = data.details.filter(d => d.required_importance === "Preferred" && d.result_status === "Matched").length;
  
  const cockpitMandEl = document.getElementById("cockpitMandatoryRatio");
  if (cockpitMandEl) cockpitMandEl.textContent = `${mandMatched} / ${mandTotal} Keahlian`;

  const cockpitPrefEl = document.getElementById("cockpitPreferredRatio");
  if (cockpitPrefEl) cockpitPrefEl.textContent = `${prefMatched} / ${prefTotal} Keahlian`;

  const printRoleEl = document.getElementById("printRoleTitle");
  if (printRoleEl) printRoleEl.textContent = data.job_role_title || data.job_title || "Target Posisi";

  const highGaps = data.details.filter(d => d.priority_level === "High");
  const medGaps = data.details.filter(d => d.priority_level === "Medium");
  const matched = data.details.filter(d => d.result_status === "Matched");

  document.getElementById("highCount").textContent = highGaps.length;
  document.getElementById("medCount").textContent = medGaps.length;
  document.getElementById("matchedCount").textContent = matched.length;

  const methodBadge = document.getElementById("analysisMethodBadge");
  if (methodBadge) methodBadge.textContent = `Metode: ${data.method_name}`;

  // Populate Side-by-Side Comparison Matrix
  const sideBySideSection = document.getElementById("sideBySideSection");
  if (sideBySideSection) sideBySideSection.classList.remove("hidden");

  const sideSubtitleEl = document.getElementById("sideBySideSubtitle");
  if (sideSubtitleEl) {
    const roleLabel = data.job_role_title || data.job_title || "posisi target";
    sideSubtitleEl.textContent = `Perbandingan langsung profil Anda terhadap ${totalReq} standar teknis ${roleLabel}`;
  }

  const sideBadgeEl = document.getElementById("sideBySideBadgeCount");
  if (sideBadgeEl) sideBadgeEl.textContent = `${totalReq} Kompetensi`;

  const tbody = document.getElementById("sideBySideTableBody");
  if (tbody) {
    tbody.innerHTML = data.details.map((item, idx) => {
      const isMandatory = item.required_importance === "Mandatory";
      const reqBadge = isMandatory 
        ? `<span class="bg-rose-50 text-rose-700 border border-rose-200 px-2 py-0.5 rounded-lg text-[10px] font-bold">Wajib (w=2)</span>`
        : `<span class="bg-sky-50 text-sky-700 border border-sky-200 px-2 py-0.5 rounded-lg text-[10px] font-bold">Diutamakan (w=1)</span>`;
      
      let statusBadge = "";
      if (item.result_status === "Matched") {
        statusBadge = `<span class="inline-flex items-center space-x-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300 shadow-2xs"><i class="fa-solid fa-circle-check text-emerald-600"></i><span>Matched</span></span>`;
      } else if (item.result_status === "Needs Verification") {
        statusBadge = `<span class="inline-flex items-center space-x-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-300 shadow-2xs"><i class="fa-solid fa-triangle-exclamation text-amber-600"></i><span>Verification</span></span>`;
      } else {
        statusBadge = `<span class="inline-flex items-center space-x-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-100 text-rose-800 border border-rose-300 shadow-2xs"><i class="fa-solid fa-circle-xmark text-rose-600"></i><span>Missing Gap</span></span>`;
      }

      const userLevelColors = {
        1: "bg-slate-100 text-slate-700 border-slate-200",
        2: "bg-sky-50 text-sky-700 border-sky-200",
        3: "bg-indigo-50 text-indigo-700 border-indigo-200 font-bold",
        4: "bg-emerald-50 text-emerald-800 border-emerald-200 font-extrabold"
      };

      const hasTested = item.tested_level !== null && item.tested_level !== undefined;
      const claimMismatch = hasTested && item.claimed_level !== null && item.claimed_level !== undefined && item.claimed_level !== item.tested_level;
      const userLevelStr = item.user_level > 0
        ? `<div class="inline-flex flex-col items-center gap-0.5">
            <span class="px-2 py-0.5 rounded-lg text-[10px] border ${userLevelColors[item.user_level] || 'bg-slate-100'} font-bold">
              ${hasTested ? `Teruji Lv.${item.tested_level}` : `Level ${item.user_level}`}
            </span>
            ${claimMismatch ? `<span class="text-[9px] text-slate-400 font-medium">Klaim Lv.${item.claimed_level}</span>` : ''}
          </div>`
        : `<span class="text-slate-400 italic text-[11px]">Belum dicatat</span>`;

      const rowBg = idx % 2 === 1 ? "bg-slate-50/40" : "bg-white";
      const safeVerif = item.verification_status || (item.evidence_url ? "Evidence-Backed" : "Self-Reported");

      return `
        <tr onclick="toggleMatrixExplainRow(${idx})" class="${rowBg} hover:bg-indigo-50/40 transition cursor-pointer group" title="Klik untuk melihat penjelasan detail">
          <td class="py-3 px-3">
            <div class="flex items-center space-x-1.5">
              <i id="matrixChevron-${idx}" class="fa-solid fa-chevron-right text-[9px] text-slate-400 group-hover:text-indigo-500 transition-transform"></i>
              <span class="font-extrabold text-slate-900 text-xs">${item.canonical_name}</span>
            </div>
          </td>
          <td class="py-3 px-3 text-slate-500 text-[11px] font-medium">${item.category}</td>
          <td class="py-3 px-3 text-center">${reqBadge}</td>
          <td class="py-3 px-3 text-center">${userLevelStr}</td>
          <td class="py-3 px-3 text-center">${statusBadge}</td>
          <td class="py-3 px-3 text-right" onclick="event.stopPropagation()">
            ${item.result_status !== 'Matched' ? (
              learningPlanSkillIds.has(item.skill_id) ? `
                <span class="inline-flex items-center space-x-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
                  <i class="fa-solid fa-check text-[9px]"></i>
                  <span>Di Roadmap</span>
                </span>
              ` : `
                <button onclick="handleAddToPlan('${item.skill_id}', '${item.canonical_name}')" class="text-indigo-600 hover:text-indigo-800 font-bold hover:underline text-[11px] inline-flex items-center space-x-1">
                  <i class="fa-solid fa-plus text-[10px]"></i>
                  <span>Roadmap</span>
                </button>
              `
            ) : `
              <span class="text-emerald-700 text-[11px] font-bold inline-flex items-center space-x-1"><i class="fa-solid fa-check text-emerald-500"></i><span>Tercapai</span></span>
            `}
          </td>
        </tr>
        <tr id="matrixExplainRow-${idx}" class="hidden bg-slate-50/80">
          <td colspan="6" class="px-4 py-3 border-b border-slate-200/70">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[11px] text-slate-700">
              <div class="space-y-1">
                <p class="leading-relaxed"><strong class="text-slate-900">Analisis:</strong> ${item.explanation}</p>
                <div class="flex flex-wrap items-center gap-2 text-[10px] text-slate-500">
                  <span class="px-2 py-0.5 rounded-md bg-white border border-slate-200 font-semibold">Status Bukti: ${safeVerif}</span>
                  ${item.evidence_url ? `<a href="${item.evidence_url}" target="_blank" class="text-indigo-600 hover:underline font-mono-tech"><i class="fa-brands fa-github mr-1"></i>Lihat Repositori</a>` : ''}
                </div>
              </div>
              <div class="flex items-center space-x-1.5 shrink-0">
                ${item.user_level > 0 ? `
                  <button type="button" onclick="openSkillAssessmentModal('${item.skill_id}', '${item.canonical_name}')" class="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-1 px-2.5 rounded-lg text-[10px] transition inline-flex items-center space-x-1">
                    <i class="fa-solid fa-clipboard-check"></i>
                    <span>Uji Skill</span>
                  </button>
                ` : ''}
                <button type="button" onclick="openDevtoModal('${item.skill_id}', '${item.canonical_name}')" class="bg-white hover:bg-indigo-50 text-indigo-700 border border-indigo-200 font-bold py-1 px-2.5 rounded-lg text-[10px] transition inline-flex items-center space-x-1">
                  <i class="fa-solid fa-book-open"></i>
                  <span>Tutorial Dev.to</span>
                </button>
              </div>
            </div>
          </td>
        </tr>
      `;
    }).join("");
  }
  updateJourneyStepper();

  // Render High Priority Cards
  const highListEl = document.getElementById("highPriorityList");
  if (highGaps.length === 0) {
    highListEl.innerHTML = `<div class="text-xs text-slate-500 py-2">Luar biasa! Tidak ada kesenjangan prioritas tinggi yang tersisa.</div>`;
  } else {
    highListEl.innerHTML = highGaps.map(g => `
      <div class="p-4 rounded-2xl border border-rose-200 bg-rose-50/40 flex flex-col md:flex-row justify-between items-start md:items-center gap-3 shadow-2xs hover:border-rose-300 transition">
        <div>
          <div class="flex items-center space-x-2">
            <span class="font-extrabold text-slate-900 text-xs">${g.canonical_name}</span>
            <span class="text-xs text-slate-500">• ${g.category}</span>
            <span class="bg-rose-100 text-rose-800 text-[10px] font-bold px-2 py-0.5 rounded-lg border border-rose-200">Wajib (w=2)</span>
          </div>
          <p class="text-xs text-rose-800 mt-1 leading-relaxed">${g.explanation}</p>
        </div>
        <div class="flex items-center space-x-2 w-full md:w-auto justify-end">
          <button onclick="openSkillDetailModal('${g.skill_id}')" class="whitespace-nowrap bg-white hover:bg-rose-50 border border-rose-300 text-rose-800 text-xs font-bold py-1.5 px-3 rounded-xl shadow-2xs transition flex items-center space-x-1.5">
            <i class="fa-solid fa-circle-info text-rose-600"></i>
            <span>Detail & Modul</span>
          </button>
          <button onclick="handleAddToPlan('${g.skill_id}', '${g.canonical_name}')" class="whitespace-nowrap bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold py-1.5 px-3 rounded-xl shadow-xs transition flex items-center space-x-1.5">
            <i class="fa-solid fa-calendar-plus"></i>
            <span>+ Rencana Belajar</span>
          </button>
        </div>
      </div>
    `).join("");
  }

  // Render Medium Priority Cards
  const medListEl = document.getElementById("mediumPriorityList");
  if (medGaps.length === 0) {
    medListEl.innerHTML = `<div class="text-xs text-slate-500 py-2">Tidak ada kesenjangan prioritas sedang.</div>`;
  } else {
    medListEl.innerHTML = medGaps.map(g => `
      <div class="p-4 rounded-2xl border border-amber-200 bg-amber-50/40 flex flex-col md:flex-row justify-between items-start md:items-center gap-3 shadow-2xs hover:border-amber-300 transition">
        <div>
          <div class="flex items-center space-x-2">
            <span class="font-extrabold text-slate-900 text-xs">${g.canonical_name}</span>
            <span class="text-xs text-slate-500">• ${g.category}</span>
            <span class="bg-amber-100 text-amber-800 text-[10px] font-bold px-2 py-0.5 rounded-lg border border-amber-200">Diutamakan (w=1)</span>
          </div>
          <p class="text-xs text-amber-800 mt-1 leading-relaxed">${g.explanation}</p>
        </div>
        <div class="flex items-center space-x-2 w-full md:w-auto justify-end">
          <button onclick="openSkillDetailModal('${g.skill_id}')" class="whitespace-nowrap bg-white hover:bg-amber-50 border border-amber-300 text-amber-800 text-xs font-bold py-1.5 px-3 rounded-xl shadow-2xs transition flex items-center space-x-1.5">
            <i class="fa-solid fa-circle-info text-amber-600"></i>
            <span>Detail & Modul</span>
          </button>
          <button onclick="handleAddToPlan('${g.skill_id}', '${g.canonical_name}')" class="whitespace-nowrap bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold py-1.5 px-3 rounded-xl shadow-xs transition flex items-center space-x-1.5">
            <i class="fa-solid fa-calendar-plus"></i>
            <span>+ Rencana Belajar</span>
          </button>
        </div>
      </div>
    `).join("");
  }

  // Render Matched Skills
  const matchedListEl = document.getElementById("matchedList");
  if (matched.length === 0) {
    matchedListEl.innerHTML = `<div class="text-xs text-slate-400 col-span-2 py-2">Belum ada keahlian yang mencapai Level 2 (Praktisi).</div>`;
  } else {
    matchedListEl.innerHTML = matched.map(m => {
      const hasTested = m.tested_level !== null && m.tested_level !== undefined;
      return `
      <div class="p-3.5 rounded-2xl border border-emerald-200 bg-emerald-50/60 flex justify-between items-center shadow-2xs">
        <div>
          <span class="font-extrabold text-slate-900 text-xs">${m.canonical_name}</span>
          <span class="text-[10px] text-emerald-800 block font-semibold">${m.category}${hasTested ? ' • Terverifikasi Tes' : ''}</span>
        </div>
        <span class="bg-emerald-100 text-emerald-800 text-xs px-2.5 py-1 rounded-xl font-extrabold border border-emerald-300 font-mono-tech shadow-2xs">
          ${hasTested ? `Teruji Lv.${m.tested_level}` : `Level ${m.user_level}`}
        </span>
      </div>
    `;
    }).join("");
  }
}

// Side-by-Side Matrix Table Search
function filterMatrixTable(query) {
  const tbody = document.getElementById("sideBySideTableBody");
  if (!tbody) return;
  const q = query.trim().toLowerCase();
  const rows = tbody.querySelectorAll("tr");
  rows.forEach(r => {
    const text = r.textContent.toLowerCase();
    if (!q || text.includes(q)) {
      r.style.display = "";
    } else {
      r.style.display = "none";
    }
  });
}


// --- 5. Modals & Explainability System ---

// Modal 1: Transparansi Rumus & Bobot
function openFormulaModal() {
  const modal = document.getElementById("formulaModal");
  if (!modal) return;

  if (latestAnalysisData && latestAnalysisData.coverage_breakdown) {
    const s = latestAnalysisData.coverage_breakdown.simple;
    const w = latestAnalysisData.coverage_breakdown.weighted;
    const simpleDescEl = document.getElementById("formulaSimpleDesc");
    const weightedListEl = document.getElementById("formulaWeightedList");
    if (simpleDescEl) {
      simpleDescEl.innerHTML = `Di mana <strong>M</strong> adalah jumlah kompetensi yang cocok (Level &ge; 2), dan <strong>N</strong> adalah total kompetensi yang disyaratkan posisi (<strong>${s.total_requirements} keahlian</strong>).`;
    }
    if (weightedListEl) {
      weightedListEl.innerHTML = `
        <li><strong>Mandatory (Wajib):</strong> Bobot <strong>w = 2</strong> (${w.mandatory_total} keahlian)</li>
        <li><strong>Preferred (Diutamakan):</strong> Bobot <strong>w = 1</strong> (${w.preferred_total} keahlian)</li>
        <li>Total bobot kebutuhan posisi = (${w.mandatory_total} x 2) + (${w.preferred_total} x 1) = <strong>${w.total_weight} Poin</strong></li>
      `;
    }
    document.getElementById("modalSimpleCalc").textContent = 
      `Perhitungan Terkini: (${s.matched_count} / ${s.total_requirements}) x 100% = ${s.score}%`;
    document.getElementById("modalWeightedCalc").textContent = 
      `Perhitungan Terkini: (${w.matched_weight} / ${w.total_weight}) x 100% = ${w.score}% (Wajib ${w.mandatory_matched}/${w.mandatory_total}, Diutamakan ${w.preferred_matched}/${w.preferred_total})`;
  } else {
    document.getElementById("modalSimpleCalc").textContent = 
      "Jalankan analisis terlebih dahulu untuk melihat kalkulasi dinamis profil Anda.";
    document.getElementById("modalWeightedCalc").textContent = 
      "Jalankan analisis terlebih dahulu untuk melihat kalkulasi dinamis profil Anda.";
  }

  modal.classList.remove("hidden");
}

function closeFormulaModal() {
  const modal = document.getElementById("formulaModal");
  if (modal) modal.classList.add("hidden");
}

// Modal 2: Kebijakan Privasi
function openPrivacyModal() {
  const modal = document.getElementById("privacyModal");
  if (!modal) return;
  modal.classList.remove("hidden");
}

function closePrivacyModal() {
  const modal = document.getElementById("privacyModal");
  if (modal) modal.classList.add("hidden");
}

// Modal 3: Detail Skill & Sumber Belajar
async function openSkillDetailModal(skillId) {
  const modal = document.getElementById("skillDetailModal");
  if (!modal) return;

  try {
    const res = await apiFetch(`${API_BASE}/skills/${skillId}`);
    if (!res.ok) throw new Error("Gagal memuat detail keterampilan");
    const skill = await res.json();

    document.getElementById("detailSkillCat").textContent = skill.category;
    document.getElementById("detailSkillName").textContent = skill.canonical_name;
    document.getElementById("detailSkillDesc").textContent = skill.description || "Kompetensi teknis standar industri untuk Junior Backend Developer.";

    const resBox = document.getElementById("detailResourceBox");
    if (skill.learning_resources && skill.learning_resources.length > 0) {
      const lr = skill.learning_resources[0];
      resBox.classList.remove("hidden");
      document.getElementById("detailResTitle").textContent = lr.title;
      document.getElementById("detailResType").innerHTML = `<i class="fa-solid fa-book-open mr-1"></i>${lr.resource_type} (${lr.difficulty})`;
      document.getElementById("detailResHours").innerHTML = `<i class="fa-solid fa-clock mr-1"></i>Estimasi: ${lr.estimated_hours} Jam`;
      const linkEl = document.getElementById("detailResLink");
      linkEl.href = lr.resource_url;
    } else {
      resBox.classList.add("hidden");
    }

    const practiceActionMap = {
      "SKL-01": "Buat program Python modular dengan tipe data terstruktur, dictionary comprehension, dan penanganan exception.",
      "SKL-02": "Rancang REST API asynchronous dengan FastAPI, dependency injection, Pydantic validation, dan dokumentasi otomatis Swagger.",
      "SKL-03": "Desain skema relasional 3NF di PostgreSQL, terapkan indeks B-tree pada foreign keys, dan lakukan query analitis dengan JOIN.",
      "SKL-04": "Implementasikan endpoint RESTful dengan standar status code HTTP (200, 201, 400, 404, 500) dan pagination berbasis offset/limit.",
      "SKL-05": "Lakukan git workflow terstruktur: commit deskriptif, branching model (feature/main), pull request, dan resolve merge conflict.",
      "SKL-06": "Tulis query SQL tingkat lanjut: subquery bersarang, aggregate functions GROUP BY, HAVING, dan agregasi window functions.",
      "SKL-08": "Buat Dockerfile multi-stage build berukuran ringan dan docker-compose.yml yang mengorkestrasi API backend dan basis data.",
      "SKL-09": "Terapkan Redis sebagai caching layer untuk mempercepat respons query berat dan rate limiting pada endpoint autentikasi.",
      "SKL-07": "Bangun otentikasi stateless berbasis JSON Web Token (JWT) dengan access token berdurasi singkat dan refresh token terenkripsi.",
      "SKL-10": "Tulis suite pengujian otomatis PyTest untuk unit tests dan integration tests, raih cakupan uji kode minimal 80%.",
      "SKL-11": "Terapkan pemisahan lapisan arsitektur bersih: controller (routes), service (business logic), dan repository (data access).",
      "SKL-12": "Rancang pipeline GitHub Actions untuk menjalankan automated linting dan pytest otomatis pada setiap pull request baru."
    };

    document.getElementById("detailPracticeAction").textContent = practiceActionMap[skill.id] || "Buat proyek mini mandiri di GitHub yang mengimplementasikan keahlian ini dan sertakan tautan repositori pada profil Anda.";

    const btnAdd = document.getElementById("btnModalAddToPlan");
    if (btnAdd) {
      btnAdd.onclick = () => {
        handleAddToPlan(skill.id, skill.canonical_name);
        closeSkillDetailModal();
      };
    }

    modal.classList.remove("hidden");
  } catch (err) {
    showAlert(err.message, "error");
  }
}

function closeSkillDetailModal() {
  const modal = document.getElementById("skillDetailModal");
  if (modal) modal.classList.add("hidden");
}

// --- Cetak / Ekspor Laporan Kesiapan Akademis ---
function printReadinessReport() {
  if (!latestAnalysisData) {
    showAlert("Jalankan analisis kesenjangan terlebih dahulu sebelum mencetak laporan.", "warning");
    return;
  }
  const dateEl = document.getElementById("printDate");
  if (dateEl) {
    const today = new Date();
    dateEl.textContent = today.toLocaleDateString("id-ID", {
      day: "numeric",
      month: "long",
      year: "numeric"
    });
  }
  switchTab("analysisTab");
  setTimeout(() => {
    window.print();
  }, 250);
}


function toggleMatrixExplainRow(idx) {
  const row = document.getElementById(`matrixExplainRow-${idx}`);
  const chevron = document.getElementById(`matrixChevron-${idx}`);
  if (!row) return;
  const isHidden = row.classList.contains("hidden");
  row.classList.toggle("hidden", !isHidden);
  if (chevron) {
    chevron.style.transform = isHidden ? "rotate(90deg)" : "rotate(0deg)";
  }
}

// ============================================================================
// CUSTOM JOB DESCRIPTION ANALYZER & LIVE JOB MATCHING
// ============================================================================
function toggleCustomJDPanel(forceOpen = null) {
  const wrapper = document.getElementById("customJDPanelWrapper");
  const btn = document.getElementById("btnToggleCustomJD");
  if (!wrapper || !btn) return;

  const shouldOpen = forceOpen !== null ? forceOpen : !wrapper.classList.contains("is-open");
  if (shouldOpen) {
    wrapper.classList.add("is-open");
    btn.innerHTML = `<i class="fa-solid fa-chevron-up text-[10px]"></i><span>Tutup Panel JD</span>`;
  } else {
    wrapper.classList.remove("is-open");
    btn.innerHTML = `<i class="fa-solid fa-chevron-down text-[10px]"></i><span>Buka Panel JD Kustom</span>`;
  }
}

function fillSampleCustomJD() {
  const titleEl = document.getElementById("customJdTitle");
  const companyEl = document.getElementById("customJdCompany");
  const textEl = document.getElementById("customJdText");
  if (titleEl) titleEl.value = "Junior Backend Engineer (Python)";
  if (companyEl) companyEl.value = "Contoh Lowongan Fintech ID";
  if (textEl) {
    textEl.value = "Kualifikasi: Menguasai Python dan FastAPI untuk membangun RESTful API. Berpengalaman dengan PostgreSQL, SQL query optimization, JWT authentication, Git workflow, Docker containerization, Redis caching, dan Unit Testing menggunakan pytest.";
  }
}

function analyzeLiveJobByIndex(index) {
  const job = liveJobsCache[index];
  if (!job) return;
  closeLiveJobsModal();
  switchTab("analysisTab");
  toggleCustomJDPanel(true);

  const titleEl = document.getElementById("customJdTitle");
  const companyEl = document.getElementById("customJdCompany");
  const textEl = document.getElementById("customJdText");

  if (titleEl) titleEl.value = job.title || "Lowongan Live";
  if (companyEl) companyEl.value = job.company || job.source_name || "";
  const categoriesText = Array.isArray(job.categories) && job.categories.length ? `\nKategori: ${job.categories.join(", ")}` : "";
  if (textEl) textEl.value = `${job.title || ""}\n${job.description || ""}${categoriesText}`.trim();

  handleRunCustomJDAnalysis();
}

async function handleRunCustomJDAnalysis() {
  const titleEl = document.getElementById("customJdTitle");
  const companyEl = document.getElementById("customJdCompany");
  const textEl = document.getElementById("customJdText");
  const previewEl = document.getElementById("customJdExtractedPreview");
  const btn = document.getElementById("btnRunCustomJD");
  const methodSelect = document.getElementById("analysisMethodSelect");

  const job_title = (titleEl?.value || "").trim();
  const company = (companyEl?.value || "").trim() || null;
  const job_description = (textEl?.value || "").trim();
  const method_name = methodSelect ? methodSelect.value : "Rule-Based Baseline";

  if (job_title.length < 2) {
    showAlert("Isi judul posisi target minimal 2 karakter.", "warning");
    return;
  }
  if (job_description.length < 15) {
    showAlert("Tempel teks deskripsi lowongan minimal 15 karakter.", "warning");
    return;
  }

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Mengekstrak & Menganalisis...</span>`;
  }

  try {
    const res = await apiFetch(`${API_BASE}/analysis/custom-jd`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_title, company, job_description, method_name })
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Gagal menganalisis deskripsi lowongan kustom.");
    }

    if (previewEl) {
      const names = data.details.map(d => d.canonical_name).join(", ");
      previewEl.innerHTML = `<span class="text-emerald-700 font-bold"><i class="fa-solid fa-check-circle mr-1"></i>${data.extracted_skill_ids.length} skill terdeteksi:</span> <span class="text-slate-700">${names}</span>`;
    }

    renderAnalysisResults({
      ...data,
      job_role_title: data.company ? `${data.job_title} (${data.company})` : data.job_title
    });
    showToast(`Analisis lowongan kustom "${data.job_title}" selesai (${data.extracted_skill_ids.length} skill terdeteksi)!`, "success", 4500);
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i><span>Ekstrak & Analisis Gap JD Ini</span>`;
    }
  }
}
