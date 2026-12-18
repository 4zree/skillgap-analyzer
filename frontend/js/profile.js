// --- Quick Skill Chips Filter & Render ---
function filterQuickChipsByCategory(category) {
  currentQuickFilter = category;
  document.querySelectorAll(".quick-filter-btn").forEach(btn => {
    if (btn.getAttribute("data-cat") === category) {
      btn.className = "quick-filter-btn px-2.5 py-1 rounded-lg bg-indigo-600 text-white font-bold text-[10px] shadow-2xs";
    } else {
      btn.className = "quick-filter-btn px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-[10px]";
    }
  });
  renderQuickChips();
}

function renderQuickChips() {
  const container = document.getElementById("quickSkillChips");
  if (!container) return;

  const addedSkillNames = new Set(userSkillsCache.map(s => s.canonical_name.toLowerCase()));

  let skillsToDisplay = CANONICAL_QUICK_SKILLS;
  if (currentQuickFilter !== "all") {
    skillsToDisplay = CANONICAL_QUICK_SKILLS.filter(s => s.role === currentQuickFilter);
  }

  container.innerHTML = skillsToDisplay.map(q => {
    const isAdded = addedSkillNames.has(q.name.toLowerCase());
    const chipStyle = isAdded 
      ? 'bg-gradient-to-r from-emerald-50 to-teal-50 border-emerald-400 text-emerald-950 font-extrabold ring-1 ring-emerald-300 shadow-xs' 
      : `${q.bg} ${q.border} ${q.text} font-semibold shadow-2xs hover:shadow-xs`;
    const checkBadge = isAdded ? '<span class="w-4 h-4 rounded-full bg-emerald-500 text-white flex items-center justify-center text-[8px] ml-1"><i class="fa-solid fa-check"></i></span>' : '';

    return `
      <button type="button" onclick="selectQuickSkill('${q.name}')" class="skill-chip inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-xl border text-xs ${chipStyle}">
        <i class="${q.icon} ${q.color} text-xs"></i>
        <span>${q.name}</span>
        ${checkBadge}
      </button>
    `;
  }).join("");
}

function selectQuickSkill(skillName) {
  const inputEl = document.getElementById("skillInput");
  if (!inputEl) return;
  inputEl.value = skillName;
  handleLiveNormalize(skillName);
  inputEl.focus();
}

// Dynamic Level Preview Visualizer in Form
function handleLevelChange(level) {
  const visualizer = document.getElementById("levelVisualizer");
  const dot = document.getElementById("levelDot");
  const desc = document.getElementById("levelDesc");
  const tag = document.getElementById("levelBadgeTag");
  if (!visualizer || !dot || !desc || !tag) return;

  const lvl = parseInt(level, 10);
  if (lvl === 1) {
    visualizer.className = "mt-2 p-2.5 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between text-[11px] transition-all";
    dot.className = "w-2.5 h-2.5 rounded-full bg-slate-400";
    desc.className = "font-bold text-slate-700";
    desc.textContent = "Level 1: Hanya Konsep (Teori / Mengenal)";
    tag.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700 border border-slate-200";
    tag.textContent = "Belum Diakui Matched";
  } else if (lvl === 2) {
    visualizer.className = "mt-2 p-2.5 rounded-xl bg-sky-50/70 border border-sky-200 flex items-center justify-between text-[11px] transition-all";
    dot.className = "w-2.5 h-2.5 rounded-full bg-sky-500";
    desc.className = "font-bold text-sky-900";
    desc.textContent = "Level 2: Praktisi Terbimbing (Perlu Bimbingan)";
    tag.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-sky-100 text-sky-800 border border-sky-200";
    tag.textContent = "Diakui Matched";
  } else if (lvl === 3) {
    visualizer.className = "mt-2 p-2.5 rounded-xl bg-indigo-50/70 border border-indigo-200 flex items-center justify-between text-[11px] transition-all";
    dot.className = "w-2.5 h-2.5 rounded-full bg-indigo-600";
    desc.className = "font-bold text-indigo-950";
    desc.textContent = "Level 3: Praktisi Mandiri (Bisa Debugging)";
    tag.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-100 text-indigo-800 border border-indigo-200";
    tag.textContent = "Diakui Matched (Mandiri)";
  } else if (lvl === 4) {
    visualizer.className = "mt-2 p-2.5 rounded-xl bg-emerald-50/70 border border-emerald-200 flex items-center justify-between text-[11px] transition-all";
    dot.className = "w-2.5 h-2.5 rounded-full bg-emerald-600";
    desc.className = "font-bold text-emerald-950";
    desc.textContent = "Level 4: Mahir / Lanjut (Arsitektur & Optimasi)";
    tag.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200";
    tag.textContent = "Diakui Matched (Expert)";
  }

  const meterWrap = document.getElementById("levelMeterSegments");
  if (meterWrap) {
    const colorMap = { 1: "bg-slate-400", 2: "bg-sky-500", 3: "bg-indigo-600", 4: "bg-emerald-500" };
    const activeColor = colorMap[lvl] || "bg-sky-500";
    Array.from(meterWrap.children).forEach((seg, idx) => {
      seg.className = `level-meter-bar ${idx < lvl ? activeColor : "bg-slate-200"}`;
    });
  }
}

// --- Live Normalizer Helper ---
function handleLiveNormalize(text) {
  clearTimeout(normalizeDebounceTimeout);
  const preview = document.getElementById("normalizePreview");
  const normText = document.getElementById("normalizeText");
  const normBadge = document.getElementById("normalizeBadge");

  if (!text || text.trim().length < 2) {
    if (preview) preview.classList.add("hidden");
    return;
  }

  normalizeDebounceTimeout = setTimeout(async () => {
    try {
      const res = await apiFetch(`${API_BASE}/skills/normalize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: text.trim() })
      });
      const data = await res.json();
      if (!preview) return;
      preview.classList.remove("hidden");

      if (data.matched) {
        normText.innerHTML = `Terpetakan ke standar: <strong class="text-indigo-800 font-extrabold">${data.canonical_name}</strong> <span class="text-slate-500 font-medium">(${data.category})</span>`;
        normBadge.textContent = "Kanonis Ditemukan";
        normBadge.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200";
      } else {
        normText.innerHTML = `Istilah belum ada di kamus standar: <em>"${data.cleaned}"</em>`;
        normBadge.textContent = "Belum Terdaftar";
        normBadge.className = "px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200";
      }
    } catch (e) {
      console.error(e);
    }
  }, 200);
}

// --- 1. User Skills Management ---
async function loadUserSkills() {
  try {
    const res = await apiFetch(`${API_BASE}/user-skills`);
    if (!res.ok) throw new Error("Gagal mengambil keterampilan");
    const skills = await res.json();
    userSkillsCache = skills;

    const countEl = document.getElementById("userSkillCount");
    if (countEl) countEl.textContent = skills.length;

    const heroCountEl = document.getElementById("heroSkillCount");
    if (heroCountEl) heroCountEl.textContent = skills.length;

    renderQuickChips();
    filterUserSkills();
    updateRadarChart(skills);
    updateJourneyStepper();

  } catch (err) {
    showAlert(err.message, "error");
  }
}

function filterUserSkills() {
  const listContainer = document.getElementById("userSkillsList");
  if (!listContainer) return;

  const searchInput = document.getElementById("searchUserSkills");
  const query = searchInput ? searchInput.value.trim().toLowerCase() : "";
  const catSelect = document.getElementById("filterUserCategory");
  const cat = catSelect ? catSelect.value : "";

  let filtered = userSkillsCache;
  if (query) {
    filtered = filtered.filter(s => 
      s.canonical_name.toLowerCase().includes(query) || 
      (s.experience_notes && s.experience_notes.toLowerCase().includes(query))
    );
  }
  if (cat) {
    filtered = filtered.filter(s => s.category === cat);
  }

  if (filtered.length === 0) {
    listContainer.innerHTML = `
      <div class="text-center py-10 text-slate-400 text-xs">
        <i class="fa-solid fa-folder-open text-3xl mb-2.5 text-indigo-300 block"></i>
        ${userSkillsCache.length === 0 ? 'Belum ada keterampilan yang dicatat. Silakan input form atau gunakan pintasan cepat di atas.' : 'Tidak ada keterampilan yang sesuai dengan kriteria filter.'}
      </div>`;
    return;
  }

  const levelColors = {
    1: "bg-slate-100 text-slate-700 border-slate-200",
    2: "bg-sky-100 text-sky-800 border-sky-300 font-bold",
    3: "bg-indigo-100 text-indigo-800 border-indigo-300 font-extrabold",
    4: "bg-emerald-100 text-emerald-800 border-emerald-300 font-extrabold"
  };

  const levelLabels = {
    1: "Level 1: Konsep",
    2: "Level 2: Terbimbing",
    3: "Level 3: Mandiri",
    4: "Level 4: Mahir"
  };

  listContainer.innerHTML = filtered.map(s => {
    const lvl = s.self_assessed_level || 1;
    const catClass = CATEGORY_BADGE_CLASSES[s.category] || "bg-slate-100 text-slate-700 border-slate-200";
    const hasTested = s.tested_level !== null && s.tested_level !== undefined;
    const testedLvl = s.tested_level;
    const testScore = s.last_test_score !== null && s.last_test_score !== undefined ? Math.round(s.last_test_score) : null;
    const testedBadge = hasTested
      ? (testedLvl >= 2
        ? `<span class="text-[10px] px-2 py-0.5 rounded-full border bg-emerald-50 text-emerald-800 border-emerald-300 font-bold inline-flex items-center space-x-1" title="Hasil Tes Verifikasi terbaru"><i class="fa-solid fa-check-double text-[9px] text-emerald-600"></i><span>Teruji: Lv.${testedLvl}${testScore !== null ? ` (${testScore}%)` : ''}</span></span>`
        : `<span class="text-[10px] px-2 py-0.5 rounded-full border bg-amber-50 text-amber-800 border-amber-300 font-bold inline-flex items-center space-x-1" title="Hasil tes masih di Level 1 — pelajari modul di Tab 4 lalu uji ulang"><i class="fa-solid fa-triangle-exclamation text-[9px] text-amber-600"></i><span>Teruji: Lv.${testedLvl}${testScore !== null ? ` (${testScore}%)` : ''}</span></span>`)
      : `<span class="text-[10px] px-2 py-0.5 rounded-full border bg-slate-50 text-slate-500 border-slate-200 font-medium">Belum Diuji</span>`;

    return `
      <div class="p-3.5 rounded-2xl border border-slate-200 hover:border-indigo-300 transition level-card-${lvl} flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2.5 shadow-2xs hover:shadow-xs">
        <div class="space-y-1.5 flex-1">
          <div class="flex flex-wrap items-center gap-2">
            <span class="font-extrabold text-slate-900 text-xs">${s.canonical_name}</span>
            <span class="text-[10px] px-2 py-0.5 rounded-full border font-bold ${catClass}">${s.category}</span>
            <span class="text-[10px] px-2 py-0.5 rounded-full border ${levelColors[lvl] || 'bg-slate-100'}" title="Klaim tingkat kemahiran mandiri">
              Klaim ${levelLabels[lvl] || `Level ${lvl}`}
            </span>
            ${testedBadge}
            ${s.evidence_url ? `
              <span class="text-[9px] px-2 py-0.5 rounded-full ${s.verification_status === 'Verified' ? 'bg-emerald-500 text-white font-extrabold' : 'bg-emerald-100 text-emerald-800 font-bold'} border border-emerald-200 inline-flex items-center space-x-1 shadow-2xs">
                <i class="fa-brands fa-github text-[10px]"></i>
                <span>${s.verification_status === 'Verified' ? '✓ Terverifikasi GitHub' : 'Bukti Mandiri'}</span>
              </span>
            ` : ''}
          </div>
          ${s.experience_notes ? `<p class="text-[11px] text-slate-600 line-clamp-1">${s.experience_notes}</p>` : ''}
          ${s.evidence_url ? `
            <div class="text-[11px]">
              <a href="${s.evidence_url}" target="_blank" class="text-indigo-600 hover:text-indigo-800 inline-flex items-center space-x-1 font-mono-tech hover:underline font-medium">
                <span>${s.evidence_url}</span>
                <i class="fa-solid fa-arrow-up-right-from-square text-[8px]"></i>
              </a>
            </div>` : ''}
        </div>
        <div class="flex items-center space-x-1.5 self-end sm:self-center">
          ${s.evidence_url ? `
            <button onclick="handleVerifyGithub('${s.skill_id}')" class="text-[10px] bg-slate-900 hover:bg-slate-800 text-white font-bold py-1.5 px-2.5 rounded-xl transition flex items-center space-x-1 shadow-2xs" title="Audit repositori menggunakan GitHub REST API">
              <i class="fa-brands fa-github text-xs"></i>
              <span>Audit GitHub</span>
            </button>
          ` : ''}
          <button onclick="openSkillAssessmentModal('${s.skill_id}', '${s.canonical_name}')" class="text-[10px] bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-1.5 px-2.5 rounded-xl transition flex items-center space-x-1 shadow-2xs" title="Latihan terbimbing & Tes Verifikasi pemahaman (memengaruhi Tab 3)">
            <i class="fa-solid fa-clipboard-check text-[10px]"></i>
            <span>Uji Skill</span>
          </button>
          <button onclick="handleDeleteSkill('${s.skill_id}')" class="text-slate-400 hover:text-rose-600 text-xs p-1.5 rounded-xl hover:bg-rose-50 transition" title="Hapus Keterampilan">
            <i class="fa-solid fa-trash-can"></i>
          </button>
        </div>
      </div>
    `;
  }).join("");
}

async function handleSaveSkill(event) {
  event.preventDefault();
  const inputEl = document.getElementById("skillInput");
  const levelEl = document.getElementById("skillLevel");
  const evidenceEl = document.getElementById("skillEvidence");
  const notesEl = document.getElementById("skillNotes");

  const payload = {
    skill_input: inputEl.value.trim(),
    self_assessed_level: parseInt(levelEl.value, 10),
    evidence_url: evidenceEl.value.trim() || null,
    experience_notes: notesEl.value.trim() || null
  };

  try {
    const res = await apiFetch(`${API_BASE}/user-skills`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Gagal menyimpan keterampilan.");
    }

    showAlert(`Keterampilan "${data.canonical_name}" berhasil dicatat! Analisis kesiapan diperbarui otomatis.`, "success");
    inputEl.value = "";
    evidenceEl.value = "";
    notesEl.value = "";
    document.getElementById("normalizePreview").classList.add("hidden");
    await loadUserSkills();
    handleRunAnalysis(true); // Instant sync to Tab 3

  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function handleDeleteSkill(skillId) {
  const ok = await showConfirmModal({
    title: "Hapus Keterampilan",
    message: "Keterampilan ini akan dihapus dari profil Anda dan skor kesenjangan akan dihitung ulang.",
    confirmLabel: "Hapus Skill"
  });
  if (!ok) return;

  try {
    const res = await apiFetch(`${API_BASE}/user-skills/${skillId}`, {
      method: "DELETE"
    });
    if (!res.ok) throw new Error("Gagal menghapus keterampilan");
    showAlert("Keterampilan telah dihapus dari profil.", "info");
    await loadUserSkills();
    handleRunAnalysis(true); // Instant sync to Tab 3
  } catch (err) {
    showAlert(err.message, "error");
  }
}

// --- Interactive Radar Chart (Chart.js) ---
function updateRadarChart(skills) {
  const canvas = document.getElementById("skillsRadarChart");
  if (!canvas || typeof Chart === 'undefined') return;

  // 8 Domain definitions
  const domains = [
    { label: "Language (Python)", ids: ["SKL-01"] },
    { label: "Framework (FastAPI)", ids: ["SKL-02"] },
    { label: "Database (Postgres/SQL)", ids: ["SKL-03", "SKL-06"] },
    { label: "API Arch (REST)", ids: ["SKL-04"] },
    { label: "VCS (Git)", ids: ["SKL-05"] },
    { label: "DevOps (Docker/CI)", ids: ["SKL-08", "SKL-12"] },
    { label: "Caching (Redis)", ids: ["SKL-09"] },
    { label: "Quality & Security", ids: ["SKL-07", "SKL-10", "SKL-11"] }
  ];

  const labels = domains.map(d => d.label);
  const userLevels = domains.map(d => {
    let maxLvl = 0;
    d.ids.forEach(id => {
      const match = skills.find(s => s.skill_id === id);
      if (match && match.self_assessed_level > maxLvl) {
        maxLvl = match.self_assessed_level;
      }
    });
    return maxLvl;
  });

  const targetLevels = [3, 3, 3, 3, 3, 2, 2, 2];

  if (radarChartInstance) {
    radarChartInstance.data.datasets[0].data = userLevels;
    radarChartInstance.update();
    return;
  }

  radarChartInstance = new Chart(canvas, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Profil Penguasaan Anda',
          data: userLevels,
          backgroundColor: 'rgba(99, 102, 241, 0.28)',
          borderColor: 'rgba(99, 102, 241, 1)',
          pointBackgroundColor: '#ffffff',
          pointBorderColor: 'rgba(99, 102, 241, 1)',
          pointBorderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointHoverBackgroundColor: 'rgba(99, 102, 241, 1)',
          pointHoverBorderColor: '#ffffff',
          borderWidth: 2.5
        },
        {
          label: 'Standar Industri Junior Backend',
          data: targetLevels,
          backgroundColor: 'rgba(16, 185, 129, 0.08)',
          borderColor: 'rgba(16, 185, 129, 0.85)',
          borderDash: [4, 4],
          pointBackgroundColor: 'rgba(16, 185, 129, 1)',
          pointRadius: 2.5,
          borderWidth: 1.5
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 4,
          ticks: {
            stepSize: 1,
            display: false
          },
          grid: {
            color: 'rgba(226, 232, 240, 0.85)'
          },
          angleLines: {
            color: 'rgba(226, 232, 240, 0.85)'
          },
          pointLabels: {
            font: {
              size: 10,
              family: "'Plus Jakarta Sans', sans-serif",
              weight: '600'
            },
            color: '#334155'
          }
        }
      },
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            font: {
              size: 11,
              family: "'Plus Jakarta Sans', sans-serif",
              weight: '600'
            },
            boxWidth: 12,
            padding: 14
          }
        }
      }
    }
  });
}


// --- Modal 4: GitHub REST API Audit Handler ---
async function handleVerifyGithub(skillId) {
  showToast("Mengaudit repositori via GitHub REST API...", "info", 3000);
  try {
    const res = await apiFetch(`${API_BASE}/user-skills/${skillId}/verify-github`, {
      method: "POST"
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Gagal melakukan verifikasi GitHub");
    }
    const data = await res.json();
    openGithubAuditModal(data);
    loadUserSkills(); // Refresh table status
  } catch (err) {
    showAlert(err.message, "error");
    showToast(err.message, "error");
  }
}

function openGithubAuditModal(data) {
  const modal = document.getElementById("githubAuditModal");
  if (!modal) return;

  const repoNameEl = document.getElementById("auditRepoFullName");
  const finalStatusEl = document.getElementById("auditFinalStatus");
  const confEl = document.getElementById("auditConfidenceScore");
  const bannerEl = document.getElementById("auditStatusBanner");
  const langEl = document.getElementById("auditPrimaryLang");
  const artifactsContainer = document.getElementById("auditArtifactsList");
  const msgEl = document.getElementById("auditMessage");

  if (repoNameEl) repoNameEl.textContent = data.owner && data.repo ? `${data.owner}/${data.repo}` : "GitHub Repository";
  if (finalStatusEl) finalStatusEl.textContent = data.status || "Unverified";
  if (confEl) confEl.textContent = `${data.confidence_score || 0}%`;

  if (bannerEl) {
    if (data.status === "Verified") {
      bannerEl.className = "p-4 rounded-2xl border bg-emerald-50 border-emerald-200 text-emerald-950 flex items-center justify-between";
    } else {
      bannerEl.className = "p-4 rounded-2xl border bg-amber-50 border-amber-200 text-amber-950 flex items-center justify-between";
    }
  }

  if (langEl) langEl.textContent = data.primary_language || "Tidak terdeteksi";

  if (artifactsContainer) {
    if (data.verified_artifacts && data.verified_artifacts.length > 0) {
      artifactsContainer.innerHTML = data.verified_artifacts.map(a => 
        `<span class="px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-800 text-[10px] font-bold border border-emerald-200 font-mono"><i class="fa-solid fa-check mr-1 text-[8px]"></i>${a}</span>`
      ).join("");
    } else {
      artifactsContainer.innerHTML = `<span class="text-slate-400 text-[11px] italic">Tidak ada artefak koding spesifik yang cocok di root repo.</span>`;
    }
  }

  if (msgEl) msgEl.textContent = data.message || "";
  modal.classList.remove("hidden");
}

function closeGithubAuditModal() {
  const modal = document.getElementById("githubAuditModal");
  if (modal) modal.classList.add("hidden");
}

// --- Zero-Retention CV PDF Parser & Batch Import ---
let parsedCvSkillsCache = [];

function closeCvImportPreview() {
  const box = document.getElementById("cvImportPreviewBox");
  if (box) box.classList.add("hidden");
  parsedCvSkillsCache = [];
}

async function handleParseCvPdf() {
  const input = document.getElementById("cvPdfInput");
  const btn = document.getElementById("btnParseCvPdf");
  const previewBox = document.getElementById("cvImportPreviewBox");
  const metaEl = document.getElementById("cvParseMeta");
  const listEl = document.getElementById("cvDetectedSkillsList");
  const repoBox = document.getElementById("cvDetectedRepoBox");
  const repoSelect = document.getElementById("cvDetectedRepoSelect");

  const file = input?.files?.[0];
  if (!file) {
    showAlert("Pilih berkas CV berformat .pdf terlebih dahulu.", "warning");
    return;
  }

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Memproses...</span>`;
  }

  try {
    const formData = new FormData();
    formData.append("file", file);

    const res = await apiFetch(`${API_BASE}/user-skills/parse-cv`, {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Gagal mengekstrak keahlian dari CV PDF.");
    }

    parsedCvSkillsCache = data.detected_skills || [];
    if (previewBox) previewBox.classList.remove("hidden");

    if (metaEl) {
      metaEl.textContent = `${data.filename} (${data.page_count} hal) — ${parsedCvSkillsCache.length} skill terdeteksi`;
    }

    if (repoBox && repoSelect) {
      if (data.detected_github_urls && data.detected_github_urls.length > 0) {
        repoBox.classList.remove("hidden");
        repoSelect.innerHTML = `<option value="">Tidak ditautkan otomatis</option>` +
          data.detected_github_urls.map(u => `<option value="${u}">${u}</option>`).join("");
      } else {
        repoBox.classList.add("hidden");
        repoSelect.innerHTML = `<option value="">Tidak ditautkan otomatis</option>`;
      }
    }

    if (listEl) {
      if (parsedCvSkillsCache.length === 0) {
        listEl.innerHTML = `<p class="text-[11px] text-amber-700 bg-amber-50 p-2.5 rounded-xl border border-amber-200">Tidak ada istilah keahlian kanonis yang cocok di teks CV ini.</p>`;
      } else {
        listEl.innerHTML = parsedCvSkillsCache.map((s, idx) => `
          <div class="flex items-center justify-between gap-2 p-2 rounded-xl bg-white border border-slate-200 text-[11px]">
            <label class="flex items-center space-x-2 cursor-pointer flex-1 min-w-0">
              <input type="checkbox" id="cvSkillCheck-${idx}" checked class="rounded text-indigo-600 focus:ring-indigo-500">
              <span class="font-bold text-slate-900 truncate">${s.canonical_name}</span>
              ${s.already_in_profile ? `<span class="text-[9px] px-1.5 py-0.5 rounded bg-slate-100 text-slate-500 font-semibold">Sudah ada</span>` : `<span class="text-[9px] px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-700 font-bold">Baru</span>`}
            </label>
            <select id="cvSkillLevel-${idx}" class="text-[10px] px-1.5 py-1 rounded-lg border border-slate-200 bg-slate-50 font-semibold">
              <option value="1">Lv 1</option>
              <option value="2" selected>Lv 2</option>
              <option value="3">Lv 3</option>
              <option value="4">Lv 4</option>
            </select>
          </div>
        `).join("");
      }
    }

    showToast(data.zero_retention_notice, "info", 4500);
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i><span>Ekstrak</span>`;
    }
  }
}

async function handleConfirmCvImport() {
  if (!parsedCvSkillsCache.length) return;

  const selectedRepo = document.getElementById("cvDetectedRepoSelect")?.value || null;
  const items = [];

  parsedCvSkillsCache.forEach((s, idx) => {
    const checked = document.getElementById(`cvSkillCheck-${idx}`)?.checked;
    const levelVal = parseInt(document.getElementById(`cvSkillLevel-${idx}`)?.value || "2", 10);
    if (checked) {
      items.push({
        skill_id: s.skill_id,
        self_assessed_level: levelVal,
        evidence_url: selectedRepo || null,
        experience_notes: "Diimpor dari ekstraksi CV PDF (zero-retention)"
      });
    }
  });

  if (items.length === 0) {
    showAlert("Centang minimal 1 keahlian untuk diimpor.", "warning");
    return;
  }

  const btn = document.getElementById("btnConfirmCvImport");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i><span>Menyimpan...</span>`;
  }

  try {
    const res = await apiFetch(`${API_BASE}/user-skills/import-batch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ items })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal mengimpor keahlian dari CV.");

    closeCvImportPreview();
    const fileInput = document.getElementById("cvPdfInput");
    if (fileInput) fileInput.value = "";

    await loadUserSkills();
    handleRunAnalysis(true);
    showToast(`Berhasil mengimpor ${data.imported_count} skill baru dan memperbarui ${data.updated_count} skill!`, "success", 4500);
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fa-solid fa-check-double"></i><span>Impor Skill Terpilih ke Profil</span>`;
    }
  }
}

