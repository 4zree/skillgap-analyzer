// --- 4. Learning Roadmap ---
async function loadLearningPlan(roleId = selectedRoleId) {
  try {
    const res = await apiFetch(`${API_BASE}/learning-plans?job_role_id=${roleId}`);
    if (!res.ok) throw new Error("Gagal mengambil rencana belajar");
    const plan = await res.json();

    const container = document.getElementById("roadmapItemsContainer");
    const emptyState = document.getElementById("roadmapEmptyState");
    learningPlanSkillIds = new Set((plan.items || []).map(i => i.skill_id));

    if (!plan.items || plan.items.length === 0) {
      container.innerHTML = "";
      emptyState.classList.remove("hidden");
      document.getElementById("roadmapProgressPct").textContent = "0% Selesai";
      document.getElementById("roadmapProgressBar").style.width = "0%";
      document.getElementById("roadmapItemsCount").textContent = "0 Modul Terjadwal";
      return;
    }

    emptyState.classList.add("hidden");
    const completedCount = plan.items.filter(i => i.status === "Completed").length;
    const pct = Math.round((completedCount / plan.items.length) * 100);

    const pctEl = document.getElementById("roadmapProgressPct");
    if (pctEl) {
      pctEl.textContent = `${pct}% Selesai`;
      pctEl.classList.toggle("readiness-celebrate", pct === 100);
    }
    document.getElementById("roadmapProgressBar").style.width = `${pct}%`;
    document.getElementById("roadmapItemsCount").textContent = `${plan.items.length} Modul Terjadwal (${completedCount} Selesai)`;
    updateJourneyStepper();

    container.innerHTML = plan.items.map((item) => {
      const statusBadges = {
        "To Do": "bg-slate-100 text-slate-700 border-slate-200",
        "In Progress": "bg-amber-100 text-amber-800 border-amber-300 font-bold",
        "Completed": "bg-emerald-100 text-emerald-800 border-emerald-300 font-extrabold"
      };

      return `
        <div class="p-4 rounded-2xl border border-slate-200/90 bg-white shadow-xs flex flex-col md:flex-row justify-between items-start md:items-center gap-3">
          <div class="space-y-1 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-[10px] font-extrabold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 rounded-full font-mono-tech">Minggu ${item.target_week}</span>
              <h4 class="font-extrabold text-slate-900 text-xs">${item.canonical_name}</h4>
              <span class="text-[10px] px-2.5 py-0.5 rounded-full border ${statusBadges[item.status] || 'bg-slate-100'}">${item.status}</span>
              ${item.status === 'Completed' ? `<span class="text-[10px] px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 font-semibold"><i class="fa-solid fa-link mr-1 text-[9px]"></i>Tersinkron ke Profil (Lv 2+)</span>` : ''}
            </div>
            ${item.resource_title ? `
              <p class="text-[11px] text-slate-600">
                <i class="fa-solid fa-book-bookmark text-indigo-500 mr-1"></i>
                <a href="${item.resource_url}" target="_blank" class="hover:underline font-semibold text-slate-800">
                  ${item.resource_title}
                  <i class="fa-solid fa-arrow-up-right-from-square text-[8px] text-slate-400 ml-0.5"></i>
                </a>
              </p>` : ''}
            <div class="flex flex-wrap items-center gap-2 pt-1">
              <div class="relative flex-1 min-w-[200px] max-w-sm">
                <i class="fa-brands fa-github absolute left-2.5 top-2 text-slate-400 text-[11px]"></i>
                <input
                  type="url"
                  id="roadmapEvidence-${item.id}"
                  value="${item.evidence_url || ''}"
                  placeholder="Tautan bukti repo GitHub (opsional)..."
                  class="w-full text-[11px] pl-7 pr-2.5 py-1 bg-slate-50 border border-slate-200 rounded-lg outline-none focus:ring-1 focus:ring-indigo-500 font-mono-tech"
                >
              </div>
              <button type="button" onclick="handleSaveRoadmapEvidence(${item.id}, '${item.status}')" class="text-[11px] bg-slate-100 hover:bg-indigo-50 text-slate-700 hover:text-indigo-700 border border-slate-200 hover:border-indigo-200 font-bold py-1 px-2.5 rounded-lg transition">
                Simpan Bukti
              </button>
            </div>
          </div>
          
          <div class="flex items-center space-x-2 w-full md:w-auto justify-between md:justify-end">
            <!-- Tutorial Dev.to Button -->
            <button onclick="openDevtoModal('${item.skill_id}', '${item.canonical_name}')" class="text-xs bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 font-bold py-1.5 px-3 rounded-xl transition flex items-center space-x-1 shadow-2xs" title="Lihat artikel tutorial praktis dari Dev.to">
              <i class="fa-solid fa-book-open text-[10px]"></i>
              <span>Tutorial Dev.to</span>
            </button>

            <!-- Status Selector -->
            <select onchange="handleUpdatePlanItemStatus(${item.id}, this.value)" class="text-xs bg-slate-50 border border-slate-300 rounded-xl py-1.5 px-2.5 outline-none focus:ring-2 focus:ring-indigo-500 font-medium">
              <option value="To Do" ${item.status === 'To Do' ? 'selected' : ''}>To Do</option>
              <option value="In Progress" ${item.status === 'In Progress' ? 'selected' : ''}>In Progress</option>
              <option value="Completed" ${item.status === 'Completed' ? 'selected' : ''}>Completed</option>
            </select>

            <button onclick="handleDeletePlanItem(${item.id})" class="text-slate-400 hover:text-rose-600 text-xs p-1.5 rounded-xl hover:bg-rose-50 transition" title="Hapus dari Rencana">
              <i class="fa-solid fa-trash-can"></i>
            </button>
          </div>
        </div>`;
    }).join("");

  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function handleAddToPlan(skillId, canonicalName) {
  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items?job_role_id=${selectedRoleId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ skill_id: skillId, target_week: 1 })
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Gagal menambahkan ke rencana belajar.");
    }

    showAlert(`Keahlian "${canonicalName}" berhasil ditambahkan ke Rencana Belajar!`, "success");
    await loadLearningPlan();
    if (latestAnalysisData) renderAnalysisResults(latestAnalysisData);

  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function handleUpdatePlanItemStatus(itemId, newStatus) {
  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${itemId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus, sync_to_profile: true })
    });

    if (!res.ok) throw new Error("Gagal memperbarui status item.");
    const data = await res.json();

    await loadLearningPlan();
    if (data.profile_synced) {
      await loadUserSkills();
      await handleRunAnalysis(true);
      markAnalysisTabUpdated();
      showToast(
        `Modul "${data.canonical_name}" selesai! Profil skill disinkronkan ke Level ${data.synced_user_level} dan analisis Tab 3 diperbarui.`,
        "success",
        4500
      );
    } else {
      showAlert(`Status modul belajar diperbarui ke "${newStatus}".`, "info");
    }

  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function handleSaveRoadmapEvidence(itemId, currentStatus) {
  const input = document.getElementById(`roadmapEvidence-${itemId}`);
  const evidenceUrl = input ? input.value.trim() : "";

  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${itemId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        status: currentStatus,
        evidence_url: evidenceUrl,
        sync_to_profile: true
      })
    });
    if (!res.ok) throw new Error("Gagal menyimpan tautan bukti.");
    const data = await res.json();
    await loadLearningPlan();
    if (data.profile_synced) {
      await loadUserSkills();
      await handleRunAnalysis(true);
    }
    showToast("Tautan bukti GitHub pada roadmap berhasil disimpan!", "success");
  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function handleDeletePlanItem(itemId) {
  const ok = await showConfirmModal({
    title: "Hapus Item Roadmap",
    message: "Keahlian ini akan dihapus dari daftar rencana belajar Anda.",
    confirmLabel: "Hapus Item"
  });
  if (!ok) return;

  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${itemId}`, {
      method: "DELETE"
    });
    if (!res.ok) throw new Error("Gagal menghapus item.");
    showAlert("Item dihapus dari rencana belajar.", "info");
    await loadLearningPlan();
    if (latestAnalysisData) renderAnalysisResults(latestAnalysisData);
  } catch (err) {
    showAlert(err.message, "error");
  }
}


// --- Modal 6: Tutorial Dev.to Handler ---
async function openDevtoModal(skillId, skillName) {
  const modal = document.getElementById("devtoArticlesModal");
  const badge = document.getElementById("devtoSkillBadge");
  const container = document.getElementById("devtoArticlesContainer");
  if (!modal) return;

  if (badge) badge.textContent = skillName || skillId;
  modal.classList.remove("hidden");

  if (container) {
    container.innerHTML = Array.from({ length: 3 }).map(() => `
      <div class="p-3 rounded-2xl border border-slate-200 bg-white space-y-2">
        <div class="h-4 w-4/5 rounded-lg skeleton-shimmer"></div>
        <div class="h-3 w-full rounded-lg skeleton-shimmer"></div>
        <div class="h-2.5 w-1/2 rounded-lg skeleton-shimmer"></div>
      </div>
    `).join("");
  }

  try {
    const res = await apiFetch(`${API_BASE}/skills/${skillId}/articles?limit=5`);
    if (!res.ok) throw new Error("Gagal mengambil artikel Dev.to");
    const articles = await res.json();

    if (!articles || articles.length === 0) {
      container.innerHTML = `<div class="text-center py-10 text-slate-400 text-xs">Belum ada artikel ditemukan untuk skill ini.</div>`;
      return;
    }

    container.innerHTML = articles.map(a => `
      <div class="p-3 rounded-2xl border border-slate-200 hover:border-indigo-300 transition bg-white shadow-2xs space-y-1">
        <a href="${a.url}" target="_blank" class="font-extrabold text-slate-900 text-xs hover:text-indigo-600 hover:underline block leading-snug">
          ${a.title}
          <i class="fa-solid fa-arrow-up-right-from-square text-[9px] text-slate-400 ml-1"></i>
        </a>
        <p class="text-[11px] text-slate-500 line-clamp-1">${a.description || ''}</p>
        <div class="flex items-center space-x-3 text-[10px] text-slate-400 pt-0.5">
          <span><i class="fa-solid fa-user mr-1"></i>${a.author}</span>
          <span>•</span>
          <span><i class="fa-solid fa-clock mr-1"></i>${a.reading_time_minutes || 3} menit baca</span>
          <span>•</span>
          <span><i class="fa-solid fa-heart text-rose-500 mr-1"></i>${a.reactions_count || 0}</span>
        </div>
      </div>
    `).join("");

  } catch (err) {
    if (container) {
      container.innerHTML = `<div class="text-center py-6 text-rose-500 text-xs">${err.message}</div>`;
    }
  }
}

function closeDevtoArticlesModal() {
  const modal = document.getElementById("devtoArticlesModal");
  if (modal) modal.classList.add("hidden");
}

