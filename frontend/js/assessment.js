// =========================================================================
// GUIDED SKILL ASSESSMENT MODAL (Tab 1: Latihan Terbimbing & Tes Verifikasi)
// =========================================================================

let assessState = {
  skillId: null,
  skillName: "",
  eligibility: null,
  attemptId: null,
  mode: "verification",
  questions: [],
  currentIndex: 0,
  answers: [],
  checkedQuestions: {}, // { [index]: { is_correct, correct_option_index, explanation } }
  hintRevealed: {},
};

function _escapeHtmlAssess(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function _setAssessView(viewName) {
  const views = ["assessLoadingView", "assessIntroView", "assessQuestionView", "assessResultView"];
  views.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("hidden", id !== viewName);
  });
}

async function openSkillAssessmentModal(skillId, skillName) {
  const modal = document.getElementById("skillAssessmentModal");
  if (!modal) return;

  assessState = {
    skillId,
    skillName: skillName || skillId,
    eligibility: null,
    attemptId: null,
    mode: "verification",
    questions: [],
    currentIndex: 0,
    answers: [],
    checkedQuestions: {},
    hintRevealed: {},
  };

  const titleBadge = document.getElementById("assessSkillBadge");
  if (titleBadge) titleBadge.textContent = assessState.skillName;

  modal.classList.remove("hidden");
  _setAssessView("assessLoadingView");

  try {
    const [res, histRes] = await Promise.all([
      apiFetch(`${API_BASE}/assessments/${skillId}/eligibility`),
      apiFetch(`${API_BASE}/assessments/${skillId}/history`)
    ]);
    if (!res.ok) throw new Error("Gagal memeriksa kelayakan asesmen skill.");
    const elig = await res.json();
    const history = histRes.ok ? await histRes.json() : [];
    assessState.eligibility = elig;
    renderAssessIntro(elig);
    renderAssessHistory(history);
    _setAssessView("assessIntroView");
  } catch (err) {
    closeSkillAssessmentModal();
    showAlert(err.message, "error");
  }
}

function closeSkillAssessmentModal() {
  const modal = document.getElementById("skillAssessmentModal");
  if (modal) modal.classList.add("hidden");
}

function renderAssessIntro(elig) {
  const claimEl = document.getElementById("assessIntroClaim");
  const testedEl = document.getElementById("assessIntroTested");
  const poolEl = document.getElementById("assessIntroPoolCount");
  const verifBtn = document.getElementById("btnStartVerification");
  const blockedBox = document.getElementById("assessBlockedBox");
  const unlockBadge = document.getElementById("assessUnlockBadge");
  const extToggleWrap = document.getElementById("assessExternalWrap");

  if (claimEl) {
    claimEl.textContent = elig.self_assessed_level ? `Level ${elig.self_assessed_level}` : "Belum dicatat";
  }
  if (testedEl) {
    if (elig.tested_level !== null && elig.tested_level !== undefined) {
      const scoreTxt = elig.last_test_score !== null && elig.last_test_score !== undefined ? ` (${Math.round(elig.last_test_score)}%)` : "";
      testedEl.textContent = `Level ${elig.tested_level}${scoreTxt}`;
      testedEl.className = elig.tested_level >= 2
        ? "text-xs font-extrabold text-emerald-700"
        : "text-xs font-extrabold text-amber-700";
    } else {
      testedEl.textContent = "Belum Diuji";
      testedEl.className = "text-xs font-bold text-slate-500";
    }
  }
  if (poolEl) {
    poolEl.textContent = `${elig.total_curated_questions} soal standar terkalibrasi (Level 1–4)`;
  }

  if (extToggleWrap) {
    extToggleWrap.classList.toggle("hidden", !elig.quizapi_configured);
  }

  if (unlockBadge) {
    unlockBadge.classList.toggle("hidden", !elig.has_roadmap_unlock);
  }

  if (verifBtn && blockedBox) {
    if (elig.can_take_verification) {
      verifBtn.disabled = false;
      verifBtn.classList.remove("opacity-50", "cursor-not-allowed");
      blockedBox.classList.add("hidden");
    } else {
      verifBtn.disabled = true;
      verifBtn.classList.add("opacity-50", "cursor-not-allowed");
      blockedBox.classList.remove("hidden");
      const msgEl = document.getElementById("assessBlockedMsg");
      if (msgEl) msgEl.textContent = elig.retake_blocked_reason || "Tes verifikasi ulang sedang dikunci sementara.";
    }
  }
}

function renderAssessHistory(history) {
  const wrap = document.getElementById("assessHistoryWrap");
  const listEl = document.getElementById("assessHistoryList");
  const trendEl = document.getElementById("assessHistoryTrendBadge");
  if (!wrap || !listEl) return;

  const completed = (history || []).filter(h => h.status === "completed");
  if (completed.length === 0) {
    wrap.classList.add("hidden");
    listEl.innerHTML = "";
    if (trendEl) trendEl.classList.add("hidden");
    return;
  }

  wrap.classList.remove("hidden");

  if (trendEl) {
    const verifs = completed.filter(h => h.mode === "verification" && h.percentage_score !== null);
    if (verifs.length >= 2) {
      const latest = Math.round(verifs[0].percentage_score);
      const prev = Math.round(verifs[1].percentage_score);
      const diff = latest - prev;
      trendEl.classList.remove("hidden");
      if (diff > 0) {
        trendEl.className = "text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200";
        trendEl.textContent = `↗ Progres Verifikasi +${diff}%`;
      } else if (diff < 0) {
        trendEl.className = "text-[10px] font-bold px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 border border-rose-200";
        trendEl.textContent = `↘ Perubahan ${diff}%`;
      } else {
        trendEl.className = "text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200";
        trendEl.textContent = `Stabil ${latest}%`;
      }
    } else {
      trendEl.classList.add("hidden");
    }
  }

  listEl.innerHTML = completed.slice(0, 8).map(item => {
    const isVerif = item.mode === "verification";
    const score = item.percentage_score !== null && item.percentage_score !== undefined ? `${Math.round(item.percentage_score)}%` : "-";
    const lvl = item.assessed_level ? `Lv.${item.assessed_level}` : "-";
    const modeChip = isVerif
      ? `<span class="px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200 font-bold text-[10px]">Verifikasi</span>`
      : `<span class="px-2 py-0.5 rounded-md bg-sky-50 text-sky-700 border border-sky-200 font-bold text-[10px]">Latihan</span>`;
    const dateStr = item.completed_at ? new Date(item.completed_at).toLocaleString("id-ID", {
      day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit"
    }) : "-";
    const lvlColor = item.assessed_level >= 2 ? "text-emerald-700" : "text-amber-700";

    return `
      <div class="flex items-center justify-between px-3 py-2 rounded-xl bg-slate-50 border border-slate-200/80 text-[11px]">
        <div class="flex items-center space-x-2">
          ${modeChip}
          <span class="font-bold text-slate-700 font-mono-tech">${score}</span>
          <span class="font-extrabold ${lvlColor} font-mono-tech">(${lvl})</span>
        </div>
        <span class="text-[10px] text-slate-400 font-medium">${dateStr}</span>
      </div>
    `;
  }).join("");
}

async function startSkillAssessment(mode) {
  const includeExternalEl = document.getElementById("assessIncludeExternal");
  const includeExternal = includeExternalEl ? includeExternalEl.checked : false;
  _setAssessView("assessLoadingView");

  try {
    const res = await apiFetch(`${API_BASE}/assessments/${assessState.skillId}/start`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode, include_external: includeExternal }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal memulai sesi asesmen.");

    assessState.attemptId = data.attempt_id;
    assessState.mode = data.mode;
    assessState.questions = data.questions || [];
    assessState.currentIndex = 0;
    assessState.answers = new Array(assessState.questions.length).fill(null);
    assessState.checkedQuestions = {};
    assessState.hintRevealed = {};

    renderCurrentAssessQuestion();
    _setAssessView("assessQuestionView");
  } catch (err) {
    if (assessState.eligibility) {
      renderAssessIntro(assessState.eligibility);
      _setAssessView("assessIntroView");
    } else {
      closeSkillAssessmentModal();
    }
    showAlert(err.message, "error");
  }
}

function renderCurrentAssessQuestion() {
  const idx = assessState.currentIndex;
  const q = assessState.questions[idx];
  const total = assessState.questions.length;
  if (!q) return;

  const isPractice = assessState.mode === "practice";
  const checkedInfo = assessState.checkedQuestions[idx];
  const selectedIdx = assessState.answers[idx];

  const modeBadge = document.getElementById("assessActiveModeBadge");
  if (modeBadge) {
    modeBadge.textContent = isPractice ? "Mode Latihan Terbimbing" : "Mode Tes Verifikasi (Memengaruhi Tab 3)";
    modeBadge.className = isPractice
      ? "text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-sky-100 text-sky-800 border border-sky-200"
      : "text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-indigo-100 text-indigo-800 border border-indigo-200";
  }

  const levelNames = {
    1: "Tahap 1 • Konsep Dasar (Bobot 1)",
    2: "Tahap 2 • Praktisi Terbimbing (Bobot 2)",
    3: "Tahap 3 • Praktisi Mandiri / Debug (Bobot 3)",
    4: "Tahap 4 • Mahir & Arsitektur (Bobot 4)",
  };
  const lvlBadge = document.getElementById("assessQuestionLevelBadge");
  if (lvlBadge) lvlBadge.textContent = levelNames[q.difficulty_level] || `Level ${q.difficulty_level}`;

  const progressText = document.getElementById("assessProgressText");
  if (progressText) progressText.textContent = `Soal ${idx + 1} dari ${total}`;

  const progressBar = document.getElementById("assessProgressBar");
  if (progressBar) progressBar.style.width = `${Math.round(((idx + 1) / total) * 100)}%`;

  const qTextEl = document.getElementById("assessQuestionText");
  if (qTextEl) qTextEl.textContent = q.question_text;

  const codeWrap = document.getElementById("assessCodeWrap");
  const codeEl = document.getElementById("assessCodeSnippet");
  if (codeWrap && codeEl) {
    if (q.code_snippet) {
      codeWrap.classList.remove("hidden");
      codeEl.textContent = q.code_snippet;
    } else {
      codeWrap.classList.add("hidden");
      codeEl.textContent = "";
    }
  }

  // Hint button & box (hanya pada Mode Latihan)
  const hintToggleBtn = document.getElementById("btnAssessToggleHint");
  const hintBox = document.getElementById("assessHintBox");
  const hintText = document.getElementById("assessHintText");
  if (hintToggleBtn && hintBox && hintText) {
    if (isPractice && q.hint) {
      hintToggleBtn.classList.remove("hidden");
      const isShown = !!assessState.hintRevealed[idx];
      hintBox.classList.toggle("hidden", !isShown);
      hintText.textContent = q.hint;
    } else {
      hintToggleBtn.classList.add("hidden");
      hintBox.classList.add("hidden");
    }
  }

  // Render opsi A/B/C/D
  const optionsEl = document.getElementById("assessOptionsContainer");
  const letters = ["A", "B", "C", "D"];
  if (optionsEl) {
    optionsEl.innerHTML = q.options.map((opt, optIdx) => {
      const isSelected = selectedIdx === optIdx;
      let cardStyle = "border-slate-200 bg-white hover:border-indigo-300 hover:bg-indigo-50/30";
      let badgeStyle = "bg-slate-100 text-slate-700";

      if (checkedInfo) {
        if (optIdx === checkedInfo.correct_option_index) {
          cardStyle = "border-emerald-500 bg-emerald-50 ring-1 ring-emerald-400";
          badgeStyle = "bg-emerald-600 text-white";
        } else if (isSelected && !checkedInfo.is_correct) {
          cardStyle = "border-rose-400 bg-rose-50 ring-1 ring-rose-300";
          badgeStyle = "bg-rose-600 text-white";
        } else {
          cardStyle = "border-slate-200 bg-slate-50/60 opacity-75";
        }
      } else if (isSelected) {
        cardStyle = "border-indigo-600 bg-indigo-50/70 ring-1 ring-indigo-500";
        badgeStyle = "bg-indigo-600 text-white";
      }

      const disabledAttr = checkedInfo ? "disabled" : "";
      return `
        <button type="button" ${disabledAttr} onclick="selectAssessOption(${optIdx})"
          class="w-full text-left p-3 rounded-2xl border ${cardStyle} transition flex items-start space-x-3 text-xs">
          <span class="w-6 h-6 rounded-lg ${badgeStyle} font-extrabold flex items-center justify-center shrink-0 text-[11px] font-mono-tech">
            ${letters[optIdx] || optIdx + 1}
          </span>
          <span class="text-slate-800 font-medium leading-relaxed pt-0.5">${_escapeHtmlAssess(opt)}</span>
        </button>
      `;
    }).join("");
  }

  // Kotak penjelasan instan (Mode Latihan)
  const feedbackBox = document.getElementById("assessInstantFeedbackBox");
  if (feedbackBox) {
    if (checkedInfo) {
      feedbackBox.classList.remove("hidden");
      feedbackBox.className = checkedInfo.is_correct
        ? "p-3.5 rounded-2xl border border-emerald-200 bg-emerald-50 text-emerald-900 space-y-2 text-xs"
        : "p-3.5 rounded-2xl border border-amber-200 bg-amber-50 text-amber-950 space-y-2 text-xs";
      feedbackBox.innerHTML = `
        <div class="flex items-center justify-between">
          <span class="font-extrabold flex items-center space-x-1.5">
            <i class="fa-solid ${checkedInfo.is_correct ? 'fa-circle-check text-emerald-600' : 'fa-lightbulb text-amber-600'}"></i>
            <span>${checkedInfo.is_correct ? 'Tepat! Pemahaman Anda benar.' : 'Belum tepat — simak pembahasannya:'}</span>
          </span>
          ${!checkedInfo.is_correct ? `
            <button type="button" onclick="openDevtoModal('${assessState.skillId}', '${_escapeHtmlAssess(assessState.skillName)}')" class="text-[10px] font-bold text-indigo-700 hover:underline flex items-center space-x-1">
              <i class="fa-solid fa-book-open"></i>
              <span>Baca Tutorial Dev.to</span>
            </button>
          ` : ''}
        </div>
        <p class="leading-relaxed text-[11px]">${_escapeHtmlAssess(checkedInfo.explanation)}</p>
      `;
    } else {
      feedbackBox.classList.add("hidden");
      feedbackBox.innerHTML = "";
    }
  }

  // Tombol navigasi bawah
  const prevBtn = document.getElementById("btnAssessPrev");
  const checkBtn = document.getElementById("btnAssessCheckPractice");
  const nextBtn = document.getElementById("btnAssessNext");
  const submitBtn = document.getElementById("btnAssessSubmit");

  if (prevBtn) prevBtn.classList.toggle("hidden", idx === 0);
  if (checkBtn) {
    const showCheck = isPractice && !checkedInfo;
    checkBtn.classList.toggle("hidden", !showCheck);
    checkBtn.disabled = selectedIdx === null;
    checkBtn.classList.toggle("opacity-50", selectedIdx === null);
  }
  const isLast = idx === total - 1;
  if (nextBtn) nextBtn.classList.toggle("hidden", isLast);
  if (submitBtn) submitBtn.classList.toggle("hidden", !isLast);
}

function selectAssessOption(optIdx) {
  if (assessState.checkedQuestions[assessState.currentIndex]) return;
  assessState.answers[assessState.currentIndex] = optIdx;
  renderCurrentAssessQuestion();
}

function toggleAssessHint() {
  const idx = assessState.currentIndex;
  assessState.hintRevealed[idx] = !assessState.hintRevealed[idx];
  renderCurrentAssessQuestion();
}

async function handleCheckPracticeAnswer() {
  const idx = assessState.currentIndex;
  const selected = assessState.answers[idx];
  if (selected === null || selected === undefined) return;

  try {
    const res = await apiFetch(`${API_BASE}/assessments/attempts/${assessState.attemptId}/check`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question_index: idx, selected_option_index: selected }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal memeriksa jawaban.");
    assessState.checkedQuestions[idx] = data;
    renderCurrentAssessQuestion();
  } catch (err) {
    showAlert(err.message, "error");
  }
}

function navigateAssessQuestion(delta) {
  const nextIdx = assessState.currentIndex + delta;
  if (nextIdx >= 0 && nextIdx < assessState.questions.length) {
    assessState.currentIndex = nextIdx;
    renderCurrentAssessQuestion();
  }
}

async function handleSubmitAssessment() {
  const unanswered = assessState.answers.filter(a => a === null || a === undefined).length;
  if (unanswered > 0 && assessState.mode === "verification") {
    showAlert(`Masih ada ${unanswered} soal yang belum dijawab. Pilih jawaban pada setiap soal terlebih dahulu.`, "warning");
    return;
  }

  _setAssessView("assessLoadingView");
  try {
    const res = await apiFetch(`${API_BASE}/assessments/attempts/${assessState.attemptId}/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers: assessState.answers }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal mengirimkan jawaban asesmen.");

    renderAssessSummary(data);
    _setAssessView("assessResultView");

    if (data.mode === "verification") {
      await loadUserSkills();
      await handleRunAnalysis(true);
      markAnalysisTabUpdated();
      showToast(
        `Tes Verifikasi ${data.canonical_name} selesai: Teruji Level ${data.assessed_level} (${Math.round(data.percentage_score)}%). Tab 3 telah diperbarui!`,
        data.assessed_level >= 2 ? "success" : "warning",
        5000
      );
    }
  } catch (err) {
    _setAssessView("assessQuestionView");
    showAlert(err.message, "error");
  }
}

function renderAssessSummary(data) {
  const scoreEl = document.getElementById("assessResultScore");
  const levelEl = document.getElementById("assessResultLevel");
  const claimVsEl = document.getElementById("assessResultClaimCompare");
  const impactEl = document.getElementById("assessResultImpact");
  const breakdownEl = document.getElementById("assessResultBreakdown");
  const gotoTab3Btn = document.getElementById("btnAssessGotoTab3");
  const gotoTab4Btn = document.getElementById("btnAssessGotoTab4");

  if (scoreEl) scoreEl.textContent = `${Math.round(data.percentage_score)}% (${data.weighted_score}/${data.max_weighted_score} bobot)`;
  if (levelEl) {
    levelEl.textContent = `Level ${data.assessed_level}`;
    levelEl.className = data.assessed_level >= 2
      ? "text-xl font-extrabold text-emerald-700 font-mono-tech"
      : "text-xl font-extrabold text-amber-700 font-mono-tech";
  }
  if (claimVsEl) {
    claimVsEl.textContent = data.claimed_level
      ? `Klaim Awal: Level ${data.claimed_level}  →  Hasil Tes: Level ${data.assessed_level}`
      : `Hasil Latihan: Level ${data.assessed_level}`;
  }
  if (impactEl) {
    impactEl.textContent = data.tab3_impact_summary;
    impactEl.className = data.mode === "verification" && data.assessed_level < 2
      ? "p-3.5 rounded-2xl border border-amber-200 bg-amber-50 text-amber-900 text-xs leading-relaxed"
      : "p-3.5 rounded-2xl border border-emerald-200 bg-emerald-50 text-emerald-900 text-xs leading-relaxed";
  }

  if (gotoTab3Btn) gotoTab3Btn.classList.toggle("hidden", data.mode !== "verification");
  if (gotoTab4Btn) gotoTab4Btn.classList.toggle("hidden", !(data.mode === "verification" && data.assessed_level < 2));

  if (breakdownEl) {
    breakdownEl.innerHTML = (data.results || []).map((r, idx) => `
      <div class="p-3.5 rounded-2xl border ${r.is_correct ? 'border-emerald-200 bg-emerald-50/40' : 'border-rose-200 bg-rose-50/40'} space-y-1.5 text-xs">
        <div class="flex items-center justify-between gap-2">
          <span class="font-extrabold text-slate-900">Soal ${idx + 1} (Level ${r.difficulty_level} • Bobot ${r.max_weight})</span>
          <span class="text-[10px] font-bold px-2 py-0.5 rounded-full ${r.is_correct ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'}">
            ${r.is_correct ? `✓ Benar (+${r.earned_weight})` : '✗ Kurang Tepat (0)'}
          </span>
        </div>
        <p class="text-slate-800 font-medium">${_escapeHtmlAssess(r.question_text)}</p>
        ${r.code_snippet ? `<pre class="p-2.5 rounded-xl bg-slate-900 text-slate-100 text-[11px] overflow-x-auto font-mono-tech">${_escapeHtmlAssess(r.code_snippet)}</pre>` : ''}
        <div class="text-[11px] space-y-0.5">
          ${r.selected_option_text ? `<p class="text-slate-600">Jawaban Anda: <strong class="${r.is_correct ? 'text-emerald-700' : 'text-rose-700'}">${_escapeHtmlAssess(r.selected_option_text)}</strong></p>` : ''}
          ${!r.is_correct ? `<p class="text-emerald-800">Jawaban Tepat: <strong>${_escapeHtmlAssess(r.correct_option_text)}</strong></p>` : ''}
        </div>
        <p class="text-[11px] text-slate-700 bg-white/80 p-2.5 rounded-xl border border-slate-200/80 leading-relaxed">
          <strong class="text-indigo-700">Pembahasan:</strong> ${_escapeHtmlAssess(r.explanation)}
        </p>
      </div>
    `).join("");
  }
}

function goToTabFromAssessment(tabId) {
  closeSkillAssessmentModal();
  switchTab(tabId);
}
