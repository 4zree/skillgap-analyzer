// SkillGap Analyzer — Entry Orchestrator
// --- Tab Management ---
function switchTab(tabId) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.classList.remove("active");
    btn.classList.add("inactive");
  });

  const activeTab = document.getElementById(tabId);
  const activeBtn = document.getElementById(`nav-${tabId}`);
  if (activeTab) activeTab.classList.remove("hidden");
  if (activeBtn) {
    activeBtn.classList.remove("inactive");
    activeBtn.classList.add("active");
  }

  // Refresh tab content dynamically
  if (tabId === "profileTab") loadUserSkills();
  if (tabId === "catalogTab") loadJobRole();
  if (tabId === "analysisTab") handleRunAnalysis(true); // Always auto-sync fresh calculation
  if (tabId === "roadmapTab") loadLearningPlan();
  if (tabId === "neo4jTab") loadNeo4jData();
}



// Initial Boot Sequence
document.addEventListener("DOMContentLoaded", () => {
  initModalDismissHandlers();
  loadUserProfile();
  loadUserSkills();
  loadJobRole();
  loadLearningPlan();
  loadLatestAnalysis();
});
