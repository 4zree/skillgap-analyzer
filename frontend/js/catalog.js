function selectTargetRole(roleId) {
  selectedRoleId = parseInt(roleId, 10);
  
  [1, 2, 3].forEach(id => {
    const btn = document.getElementById(`roleBtn-${id}`);
    const badge = document.getElementById(`roleFitBadge-${id}`);
    if (btn) {
      if (id === selectedRoleId) {
        btn.className = "px-3.5 py-1.5 rounded-xl text-xs font-bold transition shadow-xs flex items-center space-x-1.5 bg-emerald-600 text-white";
        if (badge) badge.className = "bg-emerald-700/80 text-white text-[10px] px-1.5 py-0.2 rounded-full font-mono";
      } else {
        btn.className = "px-3.5 py-1.5 rounded-xl text-xs font-bold transition shadow-xs flex items-center space-x-1.5 bg-slate-100 text-slate-700 hover:bg-slate-200";
        if (badge) badge.className = "bg-slate-200 text-slate-600 text-[10px] px-1.5 py-0.2 rounded-full font-mono";
      }
    }
  });

  const select = document.getElementById("analysisRoleSelect");
  if (select) select.value = String(selectedRoleId);

  loadJobRole(selectedRoleId);
}

function onAnalysisRoleChange(val) {
  selectTargetRole(val);
  handleRunAnalysis(true);
}


// --- 2. Job Role Catalog ---
async function loadJobRole(roleId = selectedRoleId) {
  try {
    const res = await apiFetch(`${API_BASE}/job-roles/${roleId}`);
    if (!res.ok) throw new Error("Gagal memuat katalog posisi");
    const role = await res.json();
    currentJobRole = role;

    document.getElementById("jobRoleTitle").textContent = role.title;
    document.getElementById("jobRoleDesc").textContent = role.description;

    const printRoleTitle = document.getElementById("printJobRoleTitle");
    if (printRoleTitle) printRoleTitle.textContent = role.title;

    if (role.sources && role.sources.length > 0) {
      const s = role.sources[0];
      document.getElementById("jobSourceName").textContent = s.source_name;
      document.getElementById("jobSourceNotes").textContent = `${s.source_notes} (Terkurasi: ${s.collected_at})`;
    }

    const mandatory = role.requirements.filter(r => r.importance_type === "Mandatory");
    const preferred = role.requirements.filter(r => r.importance_type === "Preferred");

    const totalWeight = role.requirements.reduce((acc, r) => acc + (r.weight || 1), 0);
    const mandWeight = mandatory.reduce((acc, r) => acc + (r.weight || 2), 0);
    const prefWeight = preferred.reduce((acc, r) => acc + (r.weight || 1), 0);

    const totalWeightEl = document.getElementById("jobRoleTotalWeight");
    if (totalWeightEl) totalWeightEl.textContent = `${totalWeight} Poin`;

    const tabCatalogBadge = document.getElementById("tabBadgeCatalog");
    if (tabCatalogBadge) tabCatalogBadge.textContent = `${totalWeight} Poin`;

    const totalSkillsCount = role.requirements.length;
    const tabProfileBadge = document.getElementById("tabBadgeProfile");
    if (tabProfileBadge) tabProfileBadge.textContent = `${totalSkillsCount} Acuan`;

    const heroTargetSkillCount = document.getElementById("heroTargetSkillCount");
    if (heroTargetSkillCount) heroTargetSkillCount.textContent = `${totalSkillsCount} Acuan`;

    const profileTargetBadge = document.getElementById("profileTargetBadge");
    if (profileTargetBadge) profileTargetBadge.textContent = `${totalSkillsCount} Kebutuhan Target`;

    const mandCountBadge = document.getElementById("catalogMandCountBadge");
    if (mandCountBadge) mandCountBadge.textContent = `${mandatory.length} Keahlian`;

    const prefCountBadge = document.getElementById("catalogPrefCountBadge");
    if (prefCountBadge) prefCountBadge.textContent = `${preferred.length} Keahlian`;

    loadCrossRoleFit();

    const breakdownSubEl = document.getElementById("jobRoleBreakdownSub");
    if (breakdownSubEl) breakdownSubEl.textContent = `(${mandatory.length} Wajib + ${preferred.length} Diutamakan)`;

    const mandSummaryEl = document.getElementById("jobRoleMandatorySummary");
    if (mandSummaryEl) mandSummaryEl.innerHTML = `${mandatory.length} Keahlian Wajib (<strong class="text-white">w=2</strong> &rarr; ${mandWeight} Poin Inti)`;

    const prefSummaryEl = document.getElementById("jobRolePreferredSummary");
    if (prefSummaryEl) prefSummaryEl.innerHTML = `${preferred.length} Keahlian Diutamakan (<strong class="text-white">w=1</strong> &rarr; ${prefWeight} Poin Tambahan)`;

    const mandatoryListEl = document.getElementById("mandatoryList");
    mandatoryListEl.innerHTML = mandatory.map(m => `
      <div class="p-3.5 rounded-2xl border border-rose-200/90 bg-rose-50/50 flex justify-between items-start hover:border-rose-300 transition shadow-2xs">
        <div>
          <span class="font-extrabold text-slate-900 text-xs">${m.canonical_name}</span>
          <span class="text-[10px] text-rose-700 block font-semibold mt-0.5">${m.category}</span>
          <p class="text-[11px] text-slate-600 mt-1 leading-relaxed">${m.description || ''}</p>
        </div>
        <span class="bg-rose-100 text-rose-800 text-[10px] font-bold px-2 py-0.5 rounded-lg font-mono-tech border border-rose-200 shadow-2xs">w=${m.weight || 2}</span>
      </div>
    `).join("");

    const preferredListEl = document.getElementById("preferredList");
    preferredListEl.innerHTML = preferred.map(p => `
      <div class="p-3.5 rounded-2xl border border-sky-200/90 bg-sky-50/50 flex justify-between items-start hover:border-sky-300 transition shadow-2xs">
        <div>
          <span class="font-extrabold text-slate-900 text-xs">${p.canonical_name}</span>
          <span class="text-[10px] text-sky-700 block font-semibold mt-0.5">${p.category}</span>
          <p class="text-[11px] text-slate-600 mt-1 leading-relaxed">${p.description || ''}</p>
        </div>
        <span class="bg-sky-100 text-sky-800 text-[10px] font-bold px-2 py-0.5 rounded-lg font-mono-tech border border-sky-200 shadow-2xs">w=${p.weight || 1}</span>
      </div>
    `).join("");

  } catch (err) {
    showAlert(err.message, "error");
  }
}


async function loadCrossRoleFit() {
  try {
    const res = await apiFetch(`${API_BASE}/analysis/cross-role-fit`);
    if (!res.ok) return;
    const fits = await res.json();
    fits.forEach((f) => {
      const badge = document.getElementById(`roleFitBadge-${f.job_role_id}`);
      if (badge) {
        badge.textContent = `${f.total_required_skills} Skill • ${Math.round(f.weighted_coverage_score)}% Fit`;
      }
    });
  } catch (e) {
    // Non-blocking preview enhancement
  }
}

// --- Modal 5: Live Job Market (Himalayas & FreeHire) ---
function openLiveJobsModal() {
  const modal = document.getElementById("liveJobsModal");
  if (modal) {
    modal.classList.remove("hidden");
    fetchLiveMarketJobs();
  }
}

function closeLiveJobsModal() {
  const modal = document.getElementById("liveJobsModal");
  if (modal) modal.classList.add("hidden");
}

async function fetchLiveMarketJobs() {
  const container = document.getElementById("liveJobsContainer");
  const queryInput = document.getElementById("liveJobQueryInput");
  const q = queryInput ? queryInput.value.trim() : "backend";

  if (container) {
    container.innerHTML = Array.from({ length: 3 }).map(() => `
      <div class="p-3.5 rounded-2xl border border-slate-200 bg-white space-y-2">
        <div class="h-3 w-20 rounded-full skeleton-shimmer"></div>
        <div class="h-4 w-3/4 rounded-lg skeleton-shimmer"></div>
        <div class="h-3 w-1/3 rounded-lg skeleton-shimmer"></div>
      </div>
    `).join("");
  }

  try {
    const res = await apiFetch(`${API_BASE}/job-roles/external/live?query=${encodeURIComponent(q)}&limit=10`);
    if (!res.ok) throw new Error("Gagal mengambil data lowongan live");
    const jobs = await res.json();
    liveJobsCache = jobs || [];

    if (!jobs || jobs.length === 0) {
      container.innerHTML = `<div class="text-center py-10 text-slate-400 text-xs">Tidak ada lowongan ditemukan untuk kueri '${q}'.</div>`;
      return;
    }

    container.innerHTML = jobs.map((j, idx) => `
      <div class="p-3.5 rounded-2xl border border-slate-200 hover:border-emerald-300 transition bg-white shadow-2xs space-y-1.5">
        <div class="flex justify-between items-start gap-2">
          <div>
            <span class="text-[10px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full">${j.source_name}</span>
            <h4 class="font-extrabold text-slate-900 text-xs mt-1">${j.title}</h4>
            <span class="text-[11px] text-slate-500 font-medium">${j.company || 'Perusahaan IT'}</span>
          </div>
          <div class="flex items-center space-x-1.5 shrink-0">
            <button type="button" onclick="analyzeLiveJobByIndex(${idx})" class="bg-indigo-600 hover:bg-indigo-700 text-white text-[11px] font-bold py-1 px-2.5 rounded-xl transition inline-flex items-center space-x-1" title="Ekstrak skill dari lowongan ini dan hitung gap Anda">
              <i class="fa-solid fa-wand-magic-sparkles text-[9px]"></i>
              <span>Cek Gap</span>
            </button>
            <a href="${j.url}" target="_blank" class="bg-slate-900 hover:bg-slate-800 text-white text-[11px] font-bold py-1 px-3 rounded-xl transition inline-flex items-center space-x-1">
              <span>Buka Loker</span>
              <i class="fa-solid fa-arrow-up-right-from-square text-[9px]"></i>
            </a>
          </div>
        </div>
      </div>
    `).join("");

  } catch (err) {
    if (container) {
      container.innerHTML = `<div class="text-center py-6 text-rose-500 text-xs">${err.message}</div>`;
    }
  }
}

async function handleSyncLiveJobs() {
  const queryInput = document.getElementById("liveJobQueryInput");
  const q = queryInput ? queryInput.value.trim() : "backend";
  const btn = document.getElementById("btnSyncLiveJobs");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin text-xs"></i><span>Menyinkronkan...</span>`;
  }

  try {
    const res = await apiFetch(`${API_BASE}/job-roles/1/sync-live?query=${encodeURIComponent(q)}&limit=5`, {
      method: "POST"
    });
    if (!res.ok) throw new Error("Gagal menyinkronkan lowongan");
    const data = await res.json();
    showToast(data.message, "success", 5000);
    loadJobRole(); // Refresh sumber terkurasi di Tab 2
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fa-solid fa-cloud-arrow-down text-xs"></i><span>Sinkronkan ke Database</span>`;
    }
  }
}

