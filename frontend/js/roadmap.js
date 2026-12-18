// --- 4. Learning Roadmap ---
let roadmapItemsCache = [];
let lessonModalState = {
  itemId: null,
  skillId: null,
  skillName: "",
  questions: [],
  answers: [],
  hintShown: {},
};

function _escapeHtmlLesson(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function loadLearningPlan(roleId = selectedRoleId) {
  try {
    const res = await apiFetch(`${API_BASE}/learning-plans?job_role_id=${roleId}`);
    if (!res.ok) throw new Error("Gagal mengambil rencana belajar");
    const plan = await res.json();
    roadmapItemsCache = plan.items || [];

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

      const canMarkCompleted = Boolean(item.checkpoint_passed || item.has_verified_github || item.status === "Completed");
      const proofBadge = item.checkpoint_passed
        ? `<span class="text-[10px] px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold"><i class="fa-solid fa-shield-check mr-1 text-[9px]"></i>Lulus Checkpoint${item.checkpoint_score !== null && item.checkpoint_score !== undefined ? ` (${Math.round(item.checkpoint_score)}%)` : ''}</span>`
        : (item.has_verified_github
          ? `<span class="text-[10px] px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold"><i class="fa-brands fa-github mr-1 text-[9px]"></i>GitHub Verified</span>`
          : `<span class="text-[10px] px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200 font-semibold"><i class="fa-solid fa-lock mr-1 text-[9px]"></i>Perlu Checkpoint</span>`);

      return `
        <div class="p-4 rounded-2xl border border-slate-200/90 bg-white shadow-xs flex flex-col md:flex-row justify-between items-start md:items-center gap-3">
          <div class="space-y-1 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-[10px] font-extrabold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 rounded-full font-mono-tech">Minggu ${item.target_week}</span>
              <h4 class="font-extrabold text-slate-900 text-xs">${item.canonical_name}</h4>
              <span class="text-[10px] px-2.5 py-0.5 rounded-full border ${statusBadges[item.status] || 'bg-slate-100'}">${item.status}</span>
              ${proofBadge}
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
            <!-- Pelajari Modul & Checkpoint Button -->
            <button onclick="openModuleLessonModal(${item.id}, '${item.skill_id}', '${item.canonical_name}')" class="text-xs bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-1.5 px-3 rounded-xl transition flex items-center space-x-1.5 shadow-2xs" title="Buka materi dasar terstruktur, referensi Wikimedia & Checkpoint pembuktian belajar">
              <i class="fa-solid fa-graduation-cap text-[11px]"></i>
              <span>Pelajari Modul</span>
            </button>

            <!-- Status Selector -->
            <select onchange="handleUpdatePlanItemStatus(${item.id}, this.value, this)" class="text-xs bg-slate-50 border border-slate-300 rounded-xl py-1.5 px-2.5 outline-none focus:ring-2 focus:ring-indigo-500 font-medium">
              <option value="To Do" ${item.status === 'To Do' ? 'selected' : ''}>To Do</option>
              <option value="In Progress" ${item.status === 'In Progress' ? 'selected' : ''}>In Progress</option>
              <option value="Completed" ${item.status === 'Completed' ? 'selected' : ''}>${canMarkCompleted ? 'Completed' : 'Completed (Butuh Checkpoint)'}</option>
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

async function handleUpdatePlanItemStatus(itemId, newStatus, selectEl = null) {
  const cachedItem = roadmapItemsCache.find(i => i.id === itemId);
  if (
    newStatus === "Completed" &&
    cachedItem &&
    !cachedItem.checkpoint_passed &&
    !cachedItem.has_verified_github
  ) {
    if (selectEl) selectEl.value = cachedItem.status || "To Do";
    showToast(
      `Selesaikan Checkpoint Pemahaman di "Pelajari Modul" terlebih dahulu untuk membuktikan belajar sebelum status menjadi Completed.`,
      "warning",
      5000
    );
    openModuleLessonModal(itemId, cachedItem.skill_id, cachedItem.canonical_name);
    return;
  }

  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${itemId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus, sync_to_profile: true, require_learning_proof: true })
    });

    const data = await res.json();
    if (!res.ok) {
      if (selectEl && cachedItem) selectEl.value = cachedItem.status || "To Do";
      throw new Error(data.detail || "Gagal memperbarui status item.");
    }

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
    } else if (data.retake_unlocked) {
      await loadUserSkills();
      await handleRunAnalysis(true);
      showToast(
        `Modul "${data.canonical_name}" selesai! Kunci Tes Verifikasi Ulang di Tab 1 telah terbuka untuk membuktikan peningkatan Anda.`,
        "success",
        5000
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


// --- Modal 10: Pelajari Modul & Checkpoint Tab 4 ---
async function openModuleLessonModal(itemId, skillId, skillName) {
  const modal = document.getElementById("moduleLessonModal");
  const loading = document.getElementById("lessonLoadingView");
  const content = document.getElementById("lessonContentView");
  const badge = document.getElementById("lessonSkillBadge");
  if (!modal) return;

  lessonModalState = {
    itemId,
    skillId,
    skillName: skillName || skillId,
    questions: [],
    answers: [],
    hintShown: {},
  };

  if (badge) badge.textContent = lessonModalState.skillName;
  modal.classList.remove("hidden");
  if (loading) loading.classList.remove("hidden");
  if (content) content.classList.add("hidden");

  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${itemId}/lesson`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal memuat materi modul.");

    lessonModalState.questions = data.checkpoint_questions || [];
    lessonModalState.answers = new Array(lessonModalState.questions.length).fill(null);

    renderModuleLessonContent(data);
    if (loading) loading.classList.add("hidden");
    if (content) content.classList.remove("hidden");
  } catch (err) {
    closeModuleLessonModal();
    showAlert(err.message, "error");
  }
}

function closeModuleLessonModal() {
  const modal = document.getElementById("moduleLessonModal");
  if (modal) modal.classList.add("hidden");
}

function renderModuleLessonContent(data) {
  const titleEl = document.getElementById("lessonModalTitle");
  const summaryEl = document.getElementById("lessonSummaryText");
  const conceptsEl = document.getElementById("lessonKeyConcepts");
  const codeWrap = document.getElementById("lessonCodeWrap");
  const codeCap = document.getElementById("lessonCodeCaption");
  const codeBlock = document.getElementById("lessonCodeBlock");
  const pitfallsEl = document.getElementById("lessonPitfallsList");
  const wikiCard = document.getElementById("lessonWikiCard");
  const wikiLang = document.getElementById("lessonWikiLang");
  const wikiExtract = document.getElementById("lessonWikiExtract");
  const wikiLink = document.getElementById("lessonWikiLink");
  const officialTitle = document.getElementById("lessonOfficialTitle");
  const officialLink = document.getElementById("lessonOfficialLink");
  const devtoBtn = document.getElementById("lessonDevtoFallbackBtn");
  const cpStatusBadge = document.getElementById("lessonCheckpointStatusBadge");
  const cpResultBox = document.getElementById("lessonCheckpointResultBox");

  if (titleEl) titleEl.textContent = data.lesson.title;
  if (summaryEl) summaryEl.textContent = data.lesson.summary;
  if (conceptsEl) {
    conceptsEl.innerHTML = (data.lesson.key_concepts || []).map(c => `<li>${_escapeHtmlLesson(c)}</li>`).join("");
  }
  if (codeWrap && codeBlock && codeCap) {
    if (data.lesson.code_example) {
      codeWrap.classList.remove("hidden");
      codeCap.textContent = data.lesson.code_caption || "Contoh Praktis:";
      codeBlock.textContent = data.lesson.code_example;
    } else {
      codeWrap.classList.add("hidden");
    }
  }
  if (pitfallsEl) {
    pitfallsEl.innerHTML = (data.lesson.common_pitfalls || []).map(p => `<li>${_escapeHtmlLesson(p)}</li>`).join("");
  }

  if (wikiCard && wikiExtract && wikiLink && wikiLang) {
    if (data.wikipedia && data.wikipedia.extract) {
      wikiLang.textContent = data.wikipedia.language || "ID";
      wikiExtract.textContent = data.wikipedia.extract;
      wikiLink.href = data.wikipedia.url;
      wikiLink.classList.remove("hidden");
    } else {
      wikiLang.textContent = "OFFLINE";
      wikiExtract.textContent = "Ringkasan Wikipedia tidak tersedia saat offline — gunakan poin konsep dan sumber resmi di samping.";
      wikiLink.classList.add("hidden");
    }
  }

  if (officialTitle && officialLink) {
    officialTitle.textContent = data.official_resource_title || `Dokumentasi Resmi ${data.canonical_name}`;
    if (data.official_resource_url) {
      officialLink.href = data.official_resource_url;
      officialLink.classList.remove("hidden");
    } else {
      officialLink.classList.add("hidden");
    }
  }

  if (devtoBtn) {
    devtoBtn.onclick = () => openDevtoModal(data.skill_id, data.canonical_name);
  }

  if (cpStatusBadge) cpStatusBadge.classList.toggle("hidden", !data.checkpoint_passed);
  if (cpResultBox) {
    cpResultBox.classList.add("hidden");
    cpResultBox.innerHTML = "";
  }

  renderCheckpointQuestions();
}

function renderCheckpointQuestions() {
  const container = document.getElementById("lessonCheckpointQuestions");
  if (!container) return;
  const letters = ["A", "B", "C", "D"];

  container.innerHTML = lessonModalState.questions.map((q, qIdx) => {
    const selected = lessonModalState.answers[qIdx];
    const hintOpen = !!lessonModalState.hintShown[qIdx];
    return `
      <div class="p-3.5 rounded-2xl bg-white border border-slate-200 space-y-2 text-xs">
        <div class="flex items-center justify-between gap-2">
          <span class="font-extrabold text-indigo-700 text-[10px] uppercase">Checkpoint ${qIdx + 1} (Level ${q.difficulty_level})</span>
          ${q.hint ? `
            <button type="button" onclick="toggleCheckpointHint(${qIdx})" class="text-[10px] font-bold text-amber-700 hover:underline">
              <i class="fa-regular fa-lightbulb mr-1"></i>${hintOpen ? 'Tutup Hint' : 'Lihat Hint'}
            </button>
          ` : ''}
        </div>
        <p class="font-bold text-slate-900 leading-relaxed">${_escapeHtmlLesson(q.question_text)}</p>
        ${q.code_snippet ? `<pre class="p-2.5 rounded-xl bg-slate-900 text-emerald-300 text-[11px] overflow-x-auto font-mono-tech">${_escapeHtmlLesson(q.code_snippet)}</pre>` : ''}
        ${hintOpen && q.hint ? `<div class="p-2.5 rounded-xl bg-amber-50 border border-amber-200 text-[11px] text-amber-900">${_escapeHtmlLesson(q.hint)}</div>` : ''}
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 pt-1">
          ${q.options.map((opt, optIdx) => {
            const isSel = selected === optIdx;
            const style = isSel
              ? "border-emerald-600 bg-emerald-50 text-emerald-950 font-bold ring-1 ring-emerald-500"
              : "border-slate-200 bg-slate-50/70 hover:border-indigo-300 text-slate-700";
            return `
              <button type="button" onclick="selectCheckpointOption(${qIdx}, ${optIdx})" class="text-left p-2.5 rounded-xl border ${style} transition flex items-start space-x-2 text-[11px]">
                <span class="font-mono-tech font-extrabold text-[10px] px-1.5 py-0.5 rounded bg-white border border-slate-200 shrink-0">${letters[optIdx]}</span>
                <span class="leading-snug">${_escapeHtmlLesson(opt)}</span>
              </button>
            `;
          }).join("")}
        </div>
      </div>
    `;
  }).join("");
}

function selectCheckpointOption(qIdx, optIdx) {
  lessonModalState.answers[qIdx] = optIdx;
  renderCheckpointQuestions();
}

function toggleCheckpointHint(qIdx) {
  lessonModalState.hintShown[qIdx] = !lessonModalState.hintShown[qIdx];
  renderCheckpointQuestions();
}

async function handleSubmitModuleCheckpoint() {
  const unanswered = lessonModalState.answers.filter(a => a === null || a === undefined).length;
  if (unanswered > 0) {
    showAlert(`Jawab seluruh ${lessonModalState.questions.length} soal Checkpoint terlebih dahulu (${unanswered} belum dipilih).`, "warning");
    return;
  }

  try {
    const res = await apiFetch(`${API_BASE}/learning-plans/items/${lessonModalState.itemId}/checkpoint`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers: lessonModalState.answers }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal menilai Checkpoint.");

    const resultBox = document.getElementById("lessonCheckpointResultBox");
    const cpStatusBadge = document.getElementById("lessonCheckpointStatusBadge");
    if (cpStatusBadge) cpStatusBadge.classList.toggle("hidden", !data.passed);

    if (resultBox) {
      resultBox.classList.remove("hidden");
      resultBox.innerHTML = `
        <div class="p-3.5 rounded-2xl border ${data.passed ? 'border-emerald-300 bg-emerald-50 text-emerald-950' : 'border-amber-300 bg-amber-50 text-amber-950'} text-xs space-y-2">
          <p class="font-extrabold flex items-center space-x-1.5">
            <i class="fa-solid ${data.passed ? 'fa-circle-check text-emerald-600' : 'fa-circle-exclamation text-amber-600'}"></i>
            <span>${_escapeHtmlLesson(data.message)}</span>
          </p>
          <div class="space-y-1.5">
            ${(data.results || []).map((r, i) => `
              <div class="p-2.5 rounded-xl bg-white/90 border border-slate-200 text-[11px] space-y-0.5">
                <div class="font-bold ${r.is_correct ? 'text-emerald-700' : 'text-rose-700'}">
                  Soal ${i + 1}: ${r.is_correct ? '✓ Benar' : `✗ Kurang Tepat (Tepat: ${_escapeHtmlLesson(r.correct_option_text)})`}
                </div>
                <p class="text-slate-600 leading-relaxed">${_escapeHtmlLesson(r.explanation)}</p>
              </div>
            `).join("")}
          </div>
        </div>
      `;
    }

    await loadLearningPlan();
    if (data.passed) {
      await loadUserSkills();
      await handleRunAnalysis(true);
      markAnalysisTabUpdated();
      if (data.retake_unlocked && !data.profile_synced) {
        showToast(`Lulus Checkpoint ${data.canonical_name}! Status Completed disahkan & Tes Verifikasi Ulang Tab 1 kini terbuka.`, "success", 5500);
      } else {
        showToast(`Lulus Checkpoint ${data.canonical_name}! Modul disahkan Completed & profil disinkronkan.`, "success", 5000);
      }
    }
  } catch (err) {
    showAlert(err.message, "error");
  }
}

