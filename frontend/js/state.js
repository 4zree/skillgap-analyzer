// SkillGap Analyzer — Modern Developer-Centric Application Logic
const API_BASE = "/api";
const AUTH_TOKEN_KEY = "skillgap_jwt_token";
let currentJobRole = null;
let currentUserProfile = null;
let userSkillsCache = [];
let latestAnalysisData = null;
let liveJobsCache = [];
let learningPlanSkillIds = new Set();
let normalizeDebounceTimeout = null;
let radarChartInstance = null;
let currentQuickFilter = "all";

function getAuthToken() {
  try {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  } catch (e) {
    return null;
  }
}

function setAuthToken(token) {
  try {
    if (token) localStorage.setItem(AUTH_TOKEN_KEY, token);
    else localStorage.removeItem(AUTH_TOKEN_KEY);
  } catch (e) {}
}

async function apiFetch(url, options = {}) {
  const token = getAuthToken();
  const headers = { ...(options.headers || {}) };
  if (token && !headers["Authorization"]) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(url, { ...options, headers });
  if (res.status === 401 && token) {
    setAuthToken(null);
    updateAuthUIState(null);
    showToast("Sesi login Anda kedaluwarsa, dialihkan ke mode demo.", "warning");
  }
  return res;
}

// Canonical skills for quick-select chips (29 skill kanonis sinkron dengan backend/app/seed.py)
const CANONICAL_QUICK_SKILLS = [
  // Backend (SKL-01 s/d SKL-12)
  { id: "SKL-01", role: "Backend", name: "Python", category: "Programming Language", icon: "fa-brands fa-python", color: "text-amber-500", bg: "bg-amber-50/80 hover:bg-amber-100/90", border: "border-amber-200/90", text: "text-amber-900" },
  { id: "SKL-02", role: "Backend", name: "FastAPI", category: "Web Framework", icon: "fa-solid fa-bolt", color: "text-emerald-500", bg: "bg-emerald-50/80 hover:bg-emerald-100/90", border: "border-emerald-200/90", text: "text-emerald-900" },
  { id: "SKL-03", role: "Backend", name: "PostgreSQL", category: "Relational Database", icon: "fa-solid fa-database", color: "text-sky-500", bg: "bg-sky-50/80 hover:bg-sky-100/90", border: "border-sky-200/90", text: "text-sky-900" },
  { id: "SKL-04", role: "Backend", name: "RESTful API", category: "API Architecture", icon: "fa-solid fa-network-wired", color: "text-indigo-500", bg: "bg-indigo-50/80 hover:bg-indigo-100/90", border: "border-indigo-200/90", text: "text-indigo-900" },
  { id: "SKL-05", role: "Backend", name: "Git", category: "Version Control", icon: "fa-brands fa-git-alt", color: "text-orange-500", bg: "bg-orange-50/80 hover:bg-orange-100/90", border: "border-orange-200/90", text: "text-orange-900" },
  { id: "SKL-06", role: "Backend", name: "Object-Oriented Programming (OOP)", category: "Methodology & Fundamentals", icon: "fa-solid fa-cubes", color: "text-fuchsia-600", bg: "bg-fuchsia-50/80 hover:bg-fuchsia-100/90", border: "border-fuchsia-200/90", text: "text-fuchsia-900" },
  { id: "SKL-07", role: "Backend", name: "Authentication & Authorization", category: "Security & Fundamentals", icon: "fa-solid fa-key", color: "text-purple-500", bg: "bg-purple-50/80 hover:bg-purple-100/90", border: "border-purple-200/90", text: "text-purple-900" },
  { id: "SKL-08", role: "Backend", name: "Docker", category: "DevOps & Containerization", icon: "fa-brands fa-docker", color: "text-blue-500", bg: "bg-blue-50/80 hover:bg-blue-100/90", border: "border-blue-200/90", text: "text-blue-900" },
  { id: "SKL-09", role: "Backend", name: "Redis", category: "NoSQL / In-Memory DB", icon: "fa-solid fa-server", color: "text-rose-500", bg: "bg-rose-50/80 hover:bg-rose-100/90", border: "border-rose-200/90", text: "text-rose-900" },
  { id: "SKL-10", role: "Backend", name: "Unit Testing & PyTest", category: "Software Quality & Testing", icon: "fa-solid fa-vial-circle-check", color: "text-teal-600", bg: "bg-teal-50/80 hover:bg-teal-100/90", border: "border-teal-200/90", text: "text-teal-900" },
  { id: "SKL-11", role: "Backend", name: "Database Migration & ORM", category: "Database & Tools", icon: "fa-solid fa-code-branch", color: "text-violet-600", bg: "bg-violet-50/80 hover:bg-violet-100/90", border: "border-violet-200/90", text: "text-violet-900" },
  { id: "SKL-12", role: "Backend", name: "Linux & Bash Basics", category: "Infrastructure & Tools", icon: "fa-solid fa-terminal", color: "text-lime-600", bg: "bg-lime-50/80 hover:bg-lime-100/90", border: "border-lime-200/90", text: "text-lime-900" },
  // Frontend (SKL-13 s/d SKL-21)
  { id: "SKL-13", role: "Frontend", name: "HTML5", category: "Web Fundamentals", icon: "fa-brands fa-html5", color: "text-orange-600", bg: "bg-orange-50/80 hover:bg-orange-100/90", border: "border-orange-200/90", text: "text-orange-950" },
  { id: "SKL-14", role: "Frontend", name: "CSS3", category: "Web Fundamentals", icon: "fa-brands fa-css3-alt", color: "text-blue-600", bg: "bg-blue-50/80 hover:bg-blue-100/90", border: "border-blue-200/90", text: "text-blue-950" },
  { id: "SKL-15", role: "Frontend", name: "JavaScript", category: "Programming Language", icon: "fa-brands fa-js", color: "text-yellow-600", bg: "bg-yellow-50/80 hover:bg-yellow-100/90", border: "border-yellow-200/90", text: "text-yellow-950" },
  { id: "SKL-16", role: "Frontend", name: "React.js", category: "Web Framework", icon: "fa-brands fa-react", color: "text-cyan-500", bg: "bg-cyan-50/80 hover:bg-cyan-100/90", border: "border-cyan-200/90", text: "text-cyan-950" },
  { id: "SKL-17", role: "Frontend", name: "REST API Client", category: "API Architecture", icon: "fa-solid fa-plug", color: "text-indigo-500", bg: "bg-indigo-50/80 hover:bg-indigo-100/90", border: "border-indigo-200/90", text: "text-indigo-950" },
  { id: "SKL-18", role: "Frontend", name: "Responsive Web Design", category: "Web Design", icon: "fa-solid fa-mobile-screen", color: "text-pink-500", bg: "bg-pink-50/80 hover:bg-pink-100/90", border: "border-pink-200/90", text: "text-pink-950" },
  { id: "SKL-19", role: "Frontend", name: "Tailwind CSS", category: "CSS Framework", icon: "fa-solid fa-wind", color: "text-teal-500", bg: "bg-teal-50/80 hover:bg-teal-100/90", border: "border-teal-200/90", text: "text-teal-950" },
  { id: "SKL-20", role: "Frontend", name: "Unit Testing (Jest)", category: "Software Quality & Testing", icon: "fa-solid fa-flask-vial", color: "text-emerald-600", bg: "bg-emerald-50/80 hover:bg-emerald-100/90", border: "border-emerald-200/90", text: "text-emerald-950" },
  { id: "SKL-21", role: "Frontend", name: "State Management", category: "Architecture & State", icon: "fa-solid fa-diagram-next", color: "text-purple-600", bg: "bg-purple-50/80 hover:bg-purple-100/90", border: "border-purple-200/90", text: "text-purple-950" },
  // Data Analyst (SKL-22 s/d SKL-29)
  { id: "SKL-22", role: "Data", name: "SQL", category: "Relational Database", icon: "fa-solid fa-table", color: "text-cyan-600", bg: "bg-cyan-50/80 hover:bg-cyan-100/90", border: "border-cyan-200/90", text: "text-cyan-950" },
  { id: "SKL-23", role: "Data", name: "Pandas", category: "Data Analysis", icon: "fa-solid fa-table-cells", color: "text-indigo-600", bg: "bg-indigo-50/80 hover:bg-indigo-100/90", border: "border-indigo-200/90", text: "text-indigo-950" },
  { id: "SKL-24", role: "Data", name: "Data Cleaning", category: "Data Processing", icon: "fa-solid fa-broom", color: "text-emerald-600", bg: "bg-emerald-50/80 hover:bg-emerald-100/90", border: "border-emerald-200/90", text: "text-emerald-950" },
  { id: "SKL-25", role: "Data", name: "Statistics", category: "Mathematics & Statistics", icon: "fa-solid fa-chart-pie", color: "text-purple-600", bg: "bg-purple-50/80 hover:bg-purple-100/90", border: "border-purple-200/90", text: "text-purple-950" },
  { id: "SKL-26", role: "Data", name: "Data Visualization", category: "Business Intelligence", icon: "fa-solid fa-chart-column", color: "text-rose-600", bg: "bg-rose-50/80 hover:bg-rose-100/90", border: "border-rose-200/90", text: "text-rose-950" },
  { id: "SKL-27", role: "Data", name: "NumPy", category: "Scientific Computing", icon: "fa-solid fa-square-root-variable", color: "text-blue-500", bg: "bg-blue-50/80 hover:bg-blue-100/90", border: "border-blue-200/90", text: "text-blue-950" },
  { id: "SKL-28", role: "Data", name: "Jupyter Notebook", category: "Development Tools", icon: "fa-solid fa-book-open", color: "text-orange-500", bg: "bg-orange-50/80 hover:bg-orange-100/90", border: "border-orange-200/90", text: "text-orange-950" },
  { id: "SKL-29", role: "Data", name: "ETL Basics", category: "Data Engineering", icon: "fa-solid fa-arrows-spin", color: "text-amber-600", bg: "bg-amber-50/80 hover:bg-amber-100/90", border: "border-amber-200/90", text: "text-amber-950" }
];

// Category color badges dictionary
const CATEGORY_BADGE_CLASSES = {
  "Programming Language": "badge-cat-language",
  "Web Framework": "badge-cat-framework",
  "Relational Database": "badge-cat-database",
  "API Architecture": "badge-cat-api",
  "Version Control": "badge-cat-vcs",
  "Security": "badge-cat-security",
  "DevOps": "badge-cat-devops",
  "Testing": "badge-cat-testing",
  "Architecture": "badge-cat-architecture",
  "Caching": "badge-cat-caching"
};

let selectedRoleId = 1;


// --- Floating Toast & Alert System ---
function showToast(message, type = "info", duration = 4000) {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const toast = document.createElement("div");
  const iconMap = {
    success: 'fa-solid fa-circle-check text-emerald-500',
    error: 'fa-solid fa-circle-xmark text-rose-500',
    info: 'fa-solid fa-circle-info text-indigo-500',
    warning: 'fa-solid fa-triangle-exclamation text-amber-500'
  };

  const borderMap = {
    success: 'border-emerald-200 bg-white/95 text-slate-800 shadow-emerald-500/10',
    error: 'border-rose-200 bg-white/95 text-slate-800 shadow-rose-500/10',
    info: 'border-indigo-200 bg-white/95 text-slate-800 shadow-indigo-500/10',
    warning: 'border-amber-200 bg-white/95 text-slate-800 shadow-amber-500/10'
  };

  toast.className = `toast-item flex items-center justify-between p-3.5 rounded-2xl shadow-xl border backdrop-blur-md transform translate-x-full transition-all duration-300 text-xs font-semibold ${borderMap[type] || borderMap.info}`;
  toast.innerHTML = `
    <div class="flex items-center space-x-2.5">
      <i class="${iconMap[type] || iconMap.info} text-base"></i>
      <span class="leading-normal">${message}</span>
    </div>
    <button onclick="this.parentElement.remove()" class="text-slate-400 hover:text-slate-700 ml-3 text-sm">
      <i class="fa-solid fa-xmark"></i>
    </button>
  `;

  container.appendChild(toast);

  requestAnimationFrame(() => {
    toast.classList.remove("translate-x-full");
    toast.classList.add("translate-x-0");
  });

  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-x-full");
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

function showAlert(message, type = "info") {
  showToast(message, type);

  // Keep alertBox synchronization for accessibility
  const box = document.getElementById("alertBox");
  const msgEl = document.getElementById("alertMessage");
  const iconEl = document.getElementById("alertIcon");
  if (!box || !msgEl) return;

  msgEl.textContent = message;
  box.className = "mb-6 p-4 rounded-2xl flex items-center justify-between text-xs font-medium shadow-xs transition-all";

  if (type === "success") {
    box.classList.add("bg-emerald-50", "border", "border-emerald-200", "text-emerald-800");
    iconEl.className = "fa-solid fa-circle-check text-emerald-600 text-base";
  } else if (type === "error") {
    box.classList.add("bg-rose-50", "border", "border-rose-200", "text-rose-800");
    iconEl.className = "fa-solid fa-circle-xmark text-rose-600 text-base";
  } else {
    box.classList.add("bg-indigo-50", "border", "border-indigo-200", "text-indigo-800");
    iconEl.className = "fa-solid fa-circle-info text-indigo-600 text-base";
  }

  box.classList.remove("hidden");
  setTimeout(hideAlert, 6000);
}

function hideAlert() {
  const box = document.getElementById("alertBox");
  if (box) box.classList.add("hidden");
}

function showConfirmModal({ title = "Konfirmasi Tindakan", message = "Apakah Anda yakin?", confirmLabel = "Ya, Lanjutkan" } = {}) {
  const modal = document.getElementById("confirmActionModal");
  const titleEl = document.getElementById("confirmModalTitle");
  const msgEl = document.getElementById("confirmModalMessage");
  const cancelBtn = document.getElementById("confirmModalCancelBtn");
  const confirmBtn = document.getElementById("confirmModalConfirmBtn");

  if (!modal || !cancelBtn || !confirmBtn) {
    return Promise.resolve(window.confirm(message));
  }

  if (titleEl) titleEl.textContent = title;
  if (msgEl) msgEl.textContent = message;
  confirmBtn.textContent = confirmLabel;
  modal.classList.remove("hidden");

  return new Promise((resolve) => {
    const cleanup = (result) => {
      modal.classList.add("hidden");
      cancelBtn.onclick = null;
      confirmBtn.onclick = null;
      resolve(result);
    };
    cancelBtn.onclick = () => cleanup(false);
    confirmBtn.onclick = () => cleanup(true);
  });
}

function animateCounter(element, targetVal, suffix = "%", duration = 550) {
  if (!element) return;
  const end = Number(targetVal) || 0;
  const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced || duration <= 0) {
    element.textContent = `${end}${suffix}`;
    return;
  }

  const start = parseFloat((element.textContent || "0").replace(/[^0-9.-]/g, "")) || 0;
  if (Math.abs(end - start) < 0.01) {
    element.textContent = `${end}${suffix}`;
    return;
  }

  const startTime = performance.now();
  const decimals = String(end).includes(".") ? 1 : 0;

  function step(now) {
    const elapsed = now - startTime;
    const t = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - t, 3);
    const current = start + (end - start) * eased;
    element.textContent = `${t < 1 ? current.toFixed(decimals) : end}${suffix}`;
    if (t < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function initModalDismissHandlers() {
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    document.querySelectorAll('[id$="Modal"]:not(.hidden)').forEach((modal) => {
      modal.classList.add("hidden");
    });
  });

  document.addEventListener("click", (e) => {
    const target = e.target;
    if (target && target.id && target.id.endsWith("Modal") && !target.classList.contains("hidden")) {
      target.classList.add("hidden");
    }
  });
}

function markAnalysisTabUpdated() {
  const dot = document.getElementById("analysisSyncDot");
  if (!dot) return;
  dot.classList.remove("hidden");
  setTimeout(() => dot.classList.add("hidden"), 5000);
}

function updateJourneyStepper() {
  const hasSkills = userSkillsCache.length > 0;
  const hasVerified = userSkillsCache.some(
    s => s.verification_status === "Verified" || s.verification_status === "Evidence-Backed" || (s.tested_level !== null && s.tested_level !== undefined)
  );
  const hasAnalysis = Boolean(latestAnalysisData && latestAnalysisData.details && latestAnalysisData.details.length > 0);
  const hasRoadmap = learningPlanSkillIds.size > 0;

  const steps = [
    { id: "journeyStep1", done: hasSkills },
    { id: "journeyStep2", done: hasVerified },
    { id: "journeyStep3", done: hasAnalysis },
    { id: "journeyStep4", done: hasRoadmap },
  ];

  steps.forEach((st) => {
    const el = document.getElementById(st.id);
    if (!el) return;
    const iconEl = el.querySelector(".journey-step-icon");
    if (st.done) {
      el.className = "flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 transition cursor-pointer hover:bg-emerald-100 whitespace-nowrap";
      if (iconEl) iconEl.innerHTML = `<i class="fa-solid fa-circle-check text-emerald-600"></i>`;
    } else {
      el.className = "flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-slate-100/80 text-slate-600 border border-slate-200/80 transition cursor-pointer hover:bg-slate-200/70 whitespace-nowrap";
      if (iconEl) iconEl.innerHTML = `<i class="fa-regular fa-circle text-slate-400"></i>`;
    }
  });
}

