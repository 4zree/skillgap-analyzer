// --- User Profile & Auth UI State ---
function updateAuthUIState(user) {
  currentUserProfile = user || null;
  const hasToken = Boolean(getAuthToken());
  const badge = document.getElementById("userNameBadge");
  const statusBadge = document.getElementById("authStatusBadge");
  const triggerBtn = document.getElementById("btnAuthTrigger");
  const printCand = document.getElementById("printCandidateName");

  if (badge && user) badge.textContent = user.name;
  if (printCand && user) printCand.textContent = user.name;

  if (statusBadge) {
    if (hasToken && user) {
      statusBadge.textContent = "JWT Aktif";
      statusBadge.className = "bg-emerald-50 text-emerald-700 border border-emerald-200/80 px-2 py-0.5 rounded-full text-[10px] font-bold";
    } else {
      statusBadge.textContent = "Mode Demo";
      statusBadge.className = "bg-amber-50 text-amber-700 border border-amber-200/80 px-2 py-0.5 rounded-full text-[10px] font-bold";
    }
  }

  if (triggerBtn) {
    triggerBtn.title = hasToken
      ? `Masuk sebagai ${user?.name || "Pengguna"} — Klik untuk kelola sesi atau keluar`
      : "Mode Demo — Klik untuk Masuk atau Daftar Akun JWT";
  }

  const loggedInPanel = document.getElementById("authLoggedInPanel");
  const guestPanel = document.getElementById("authGuestPanel");
  if (loggedInPanel && guestPanel) {
    if (hasToken && user) {
      loggedInPanel.classList.remove("hidden");
      guestPanel.classList.add("hidden");
      const nameEl = document.getElementById("authActiveName");
      const emailEl = document.getElementById("authActiveEmail");
      const careerEl = document.getElementById("authActiveCareer");
      if (nameEl) nameEl.textContent = user.name;
      if (emailEl) emailEl.textContent = user.email;
      if (careerEl) careerEl.textContent = `Target: ${user.target_career || "Junior Backend Developer"}`;

      const isDemoUser = (user.email || "").trim().toLowerCase() === "rian@mahasiswa.ac.id";
      const deleteBtn = document.getElementById("btnDeleteAccount");
      const demoHint = document.getElementById("demoAccountDeleteHint");
      if (deleteBtn) {
        deleteBtn.disabled = isDemoUser;
        deleteBtn.classList.toggle("opacity-50", isDemoUser);
        deleteBtn.classList.toggle("cursor-not-allowed", isDemoUser);
      }
      if (demoHint) {
        demoHint.classList.toggle("hidden", !isDemoUser);
      }
    } else {
      loggedInPanel.classList.add("hidden");
      guestPanel.classList.remove("hidden");
    }
  }
}

async function loadUserProfile() {
  try {
    const res = await apiFetch(`${API_BASE}/auth/me`);
    if (res.ok) {
      const user = await res.json();
      updateAuthUIState(user);
    } else {
      updateAuthUIState(null);
    }
  } catch (e) {
    console.warn("Could not load user profile:", e);
  }
}


// ============================================================================
// MODAL 7: AUTENTIKASI JWT MULTI-USER & KONTROL AKUN UU PDP
// ============================================================================
function openAuthModal() {
  const modal = document.getElementById("authModal");
  if (!modal) return;
  updateAuthUIState(currentUserProfile);
  modal.classList.remove("hidden");
}

function closeAuthModal() {
  const modal = document.getElementById("authModal");
  if (modal) modal.classList.add("hidden");
}

function switchAuthTab(mode) {
  const loginForm = document.getElementById("loginForm");
  const regForm = document.getElementById("registerForm");
  const btnLogin = document.getElementById("authTabLoginBtn");
  const btnReg = document.getElementById("authTabRegisterBtn");

  if (!loginForm || !regForm) return;
  if (mode === "register") {
    loginForm.classList.add("hidden");
    regForm.classList.remove("hidden");
    if (btnReg) btnReg.className = "py-2 rounded-lg bg-white text-indigo-700 shadow-2xs transition";
    if (btnLogin) btnLogin.className = "py-2 rounded-lg text-slate-600 hover:text-slate-900 transition";
  } else {
    regForm.classList.add("hidden");
    loginForm.classList.remove("hidden");
    if (btnLogin) btnLogin.className = "py-2 rounded-lg bg-white text-indigo-700 shadow-2xs transition";
    if (btnReg) btnReg.className = "py-2 rounded-lg text-slate-600 hover:text-slate-900 transition";
  }
}

async function performJwtLogin(email, password) {
  const body = new URLSearchParams();
  body.append("username", email.trim().toLowerCase());
  body.append("password", password);

  const res = await fetch(`${API_BASE}/auth/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: body.toString()
  });

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Email atau kata sandi tidak valid.");
  }

  setAuthToken(data.access_token);
  updateAuthUIState(data.user);
  closeAuthModal();
  await Promise.all([loadUserSkills(), loadLatestAnalysis(), loadLearningPlan()]);
  showToast(`Berhasil masuk sebagai ${data.user.name} (JWT aktif)!`, "success");
}

async function handleLoginSubmit(event) {
  event.preventDefault();
  const email = document.getElementById("loginEmail")?.value || "";
  const password = document.getElementById("loginPassword")?.value || "";
  const btn = document.getElementById("btnLoginSubmit");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Memverifikasi...";
  }

  try {
    await performJwtLogin(email, password);
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Masuk dengan JWT";
    }
  }
}

async function handleRegisterSubmit(event) {
  event.preventDefault();
  const name = document.getElementById("registerName")?.value || "";
  const email = document.getElementById("registerEmail")?.value || "";
  const target_career = document.getElementById("registerCareer")?.value || "Junior Backend Developer";
  const password = document.getElementById("registerPassword")?.value || "";
  const btn = document.getElementById("btnRegisterSubmit");

  if (btn) {
    btn.disabled = true;
    btn.textContent = "Mendaftarkan akun...";
  }

  try {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password, target_career })
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Gagal mendaftarkan akun baru.");
    }
    await performJwtLogin(email, password);
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Buat Akun & Masuk Otomatis";
    }
  }
}

async function handleLogout() {
  setAuthToken(null);
  closeAuthModal();
  await loadUserProfile();
  await Promise.all([loadUserSkills(), loadLatestAnalysis(), loadLearningPlan()]);
  showToast("Anda telah keluar. Kembali ke akun Mode Demo.", "info");
}

async function handleDeleteMyAccount() {
  if (!getAuthToken()) return;
  const ok = await showConfirmModal({
    title: "Hapus Akun Permanen (UU PDP)",
    message: "Akun beserta seluruh skill, riwayat analisis, dan roadmap belajar Anda akan dihapus PERMANEN. Tindakan ini tidak dapat dibatalkan.",
    confirmLabel: "Ya, Hapus Permanen"
  });
  if (!ok) return;
  try {
    const res = await apiFetch(`${API_BASE}/auth/me`, { method: "DELETE" });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Gagal menghapus akun.");
    setAuthToken(null);
    closeAuthModal();
    await loadUserProfile();
    await Promise.all([loadUserSkills(), loadLatestAnalysis(), loadLearningPlan()]);
    showToast(data.message || "Akun berhasil dihapus secara permanen.", "success", 5000);
  } catch (err) {
    showAlert(err.message, "error");
  }
}

