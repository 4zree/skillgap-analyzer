// ============================================================================
// TAB 5: NEO4J KNOWLEDGE GRAPH & CYPHER QUERY EXPLORER LOGIC
// ============================================================================
let selectedNeo4jRoleId = 1;
let activeNeo4jQueryId = "gap_mandatory";
let activeNeo4jCategory = "all";
let activeNeo4jDisplayMode = "code"; // 'code' | 'table' | 'explanation'
let neo4jQueriesCache = [];
let neo4jGraphDataCache = null;
let filterGraphGapOnly = false;

// Canvas Visualizer State
let canvasNodes = [];
let canvasEdges = [];
let draggedNode = null;
let hoveredNode = null;
let selectedCanvasNode = null;
let canvasAnimFrame = null;
let isCanvasDragging = false;
let dragOffset = { x: 0, y: 0 };
let canvasResizeObserver = null;

async function loadNeo4jData() {
  const statusBadge = document.getElementById("neo4jStatusBadge");
  if (statusBadge) {
    statusBadge.textContent = "Sinkronisasi Graf...";
    statusBadge.className = "text-[10px] text-amber-300 bg-amber-950/80 border border-amber-800/80 px-2 py-0.5 rounded-md font-sans font-semibold animate-pulse";
  }

  try {
    // 1. Fetch Queries from backend
    const queriesRes = await apiFetch(`${API_BASE}/neo4j/queries?role_id=${selectedNeo4jRoleId}`);
    if (queriesRes.ok) {
      const qData = await queriesRes.json();
      neo4jQueriesCache = qData.queries || [];
      renderActiveNeo4jQuery();
    }

    // 2. Fetch Graph Topology Data
    const graphRes = await apiFetch(`${API_BASE}/neo4j/graph-data?role_id=${selectedNeo4jRoleId}`);
    if (graphRes.ok) {
      neo4jGraphDataCache = await graphRes.json();
      
      const statNodes = document.getElementById("neo4jStatNodes");
      const statEdges = document.getElementById("neo4jStatEdges");
      if (statNodes) statNodes.textContent = neo4jGraphDataCache.total_nodes;
      if (statEdges) statEdges.textContent = neo4jGraphDataCache.total_edges;

      initNeo4jCanvasGraph(neo4jGraphDataCache);
    }

    if (statusBadge) {
      statusBadge.textContent = "Live DB Linked";
      statusBadge.className = "text-[10px] text-emerald-300 bg-emerald-950/80 border border-emerald-800/80 px-2 py-0.5 rounded-md font-sans font-semibold";
    }
  } catch (err) {
    console.error("Gagal memuat data Neo4j:", err);
    if (statusBadge) {
      statusBadge.textContent = "Koneksi Offline";
      statusBadge.className = "text-[10px] text-rose-300 bg-rose-950/80 border border-rose-800/80 px-2 py-0.5 rounded-md font-sans font-semibold";
    }
    showAlert("Gagal memuat data kueri Neo4j: " + err.message, "error");
  }
}

function selectNeo4jRole(roleId) {
  selectedNeo4jRoleId = parseInt(roleId, 10);

  [1, 2, 3].forEach(id => {
    const btn = document.getElementById(`neoRoleBtn-${id}`);
    if (btn) {
      if (id === selectedNeo4jRoleId) {
        btn.className = "flex-1 sm:flex-initial px-3.5 py-1.5 rounded-xl text-xs font-bold transition shadow-xs flex items-center justify-center space-x-1.5 bg-cyan-600 text-white";
      } else {
        btn.className = "flex-1 sm:flex-initial px-3.5 py-1.5 rounded-xl text-xs font-bold transition shadow-xs flex items-center justify-center space-x-1.5 bg-slate-100 text-slate-700 hover:bg-slate-200";
      }
    }
  });

  loadNeo4jData();
}

function filterNeo4jCategory(cat) {
  activeNeo4jCategory = cat;

  ["all", "gap", "action", "schema"].forEach(c => {
    const btn = document.getElementById(`catBtn-${c}`);
    if (btn) {
      if (c === cat) {
        btn.className = "neo-cat-tab active px-2.5 py-1 rounded-lg border text-xs font-bold whitespace-nowrap";
      } else {
        btn.className = "neo-cat-tab inactive px-2.5 py-1 rounded-lg border text-xs font-bold whitespace-nowrap";
      }
    }
  });

  const allPresetBtns = document.querySelectorAll("#neo4jPresetButtonsContainer .query-preset-btn");
  let firstVisibleQueryId = null;

  allPresetBtns.forEach(btn => {
    const btnCat = btn.getAttribute("data-cat");
    if (cat === "all" || btnCat === cat) {
      btn.classList.remove("hidden");
      if (!firstVisibleQueryId) {
        firstVisibleQueryId = btn.id.replace("btnQuery-", "");
      }
    } else {
      btn.classList.add("hidden");
    }
  });

  // Jika tombol kueri yang aktif tersembunyi karena filter kategori, pindah ke kueri pertama yang terlihat
  const currentActiveBtn = document.getElementById(`btnQuery-${activeNeo4jQueryId}`);
  if (currentActiveBtn && currentActiveBtn.classList.contains("hidden") && firstVisibleQueryId) {
    switchNeo4jQuery(firstVisibleQueryId);
  }
}

function setNeo4jDisplayMode(mode) {
  activeNeo4jDisplayMode = mode;

  const codeView = document.getElementById("neo4jViewContainerCode");
  const tableView = document.getElementById("neo4jViewContainerTable");
  const explView = document.getElementById("neo4jViewContainerExplanation");

  const btnCode = document.getElementById("btnViewCode");
  const btnTable = document.getElementById("btnViewTable");
  const btnExpl = document.getElementById("btnViewExplanation");

  if (codeView) codeView.classList.toggle("hidden", mode !== "code");
  if (tableView) tableView.classList.toggle("hidden", mode !== "table");
  if (explView) explView.classList.toggle("hidden", mode !== "explanation");

  const activeBtnClass = "flex-1 py-2 px-3 rounded-xl bg-white text-indigo-700 shadow-xs flex items-center justify-center space-x-1.5 transition";
  const inactiveBtnClass = "flex-1 py-2 px-3 rounded-xl text-slate-600 hover:text-slate-900 flex items-center justify-center space-x-1.5 transition";

  if (btnCode) btnCode.className = mode === "code" ? activeBtnClass : inactiveBtnClass;
  if (btnTable) btnTable.className = mode === "table" ? activeBtnClass : inactiveBtnClass;
  if (btnExpl) btnExpl.className = mode === "explanation" ? activeBtnClass : inactiveBtnClass;
}

function switchNeo4jQuery(queryId) {
  activeNeo4jQueryId = queryId;

  const queryPresetIds = [
    "gap_mandatory", "gap_preferred", "matched_verified", 
    "learning_path", "coverage_metrics", "career_recommendation",
    "market_centrality", "graph_schema", "seed_preview"
  ];

  queryPresetIds.forEach(id => {
    const btn = document.getElementById(`btnQuery-${id}`);
    if (btn) {
      if (id === queryId) {
        btn.classList.add("bg-indigo-50", "border-indigo-300", "text-indigo-950", "shadow-xs", "ring-2", "ring-indigo-400/30");
        btn.classList.remove("bg-white", "border-slate-200", "text-slate-700", "hover:bg-slate-50");
      } else {
        btn.classList.remove("bg-indigo-50", "border-indigo-300", "text-indigo-950", "shadow-xs", "ring-2", "ring-indigo-400/30");
        btn.classList.add("bg-white", "border-slate-200", "text-slate-700", "hover:bg-slate-50");
      }
    }
  });

  renderActiveNeo4jQuery();
}

function renderActiveNeo4jQuery() {
  if (!neo4jQueriesCache || neo4jQueriesCache.length === 0) return;

  const currentQuery = neo4jQueriesCache.find(q => q.id === activeNeo4jQueryId) || neo4jQueriesCache[0];
  if (!currentQuery) return;

  const titleEl = document.getElementById("neo4jQueryTitle");
  const descEl = document.getElementById("neo4jQueryDesc");
  const catBadge = document.getElementById("neo4jActiveCategoryBadge");
  const paramsEl = document.getElementById("neo4jParamsText");
  const explContainer = document.getElementById("neo4jExplanationContainer");

  if (titleEl) titleEl.textContent = currentQuery.title;
  if (descEl) descEl.textContent = currentQuery.description;
  if (catBadge) catBadge.textContent = currentQuery.category;

  if (paramsEl) {
    const paramEntries = Object.entries(currentQuery.parameters || {});
    if (paramEntries.length > 0) {
      paramsEl.textContent = "Parameter Kueri: " + paramEntries.map(([k, v]) => `$${k} = ${v}`).join(", ");
    } else {
      paramsEl.textContent = "Parameter Kueri: Global (Tanpa Variabel Filter)";
    }
  }

  // 1. Render Kode Cypher dengan Nomor Baris
  const codeLines = currentQuery.cypher.split("\n");
  const lineNumbersEl = document.getElementById("cypherLineNumbers");
  if (lineNumbersEl) {
    lineNumbersEl.innerHTML = codeLines.map((_, i) => `<div>${i + 1}</div>`).join("");
  }

  const codeBodyEl = document.getElementById("cypherCodeBody");
  if (codeBodyEl) {
    codeBodyEl.innerHTML = `<code>${highlightCypherSyntax(currentQuery.cypher)}</code>`;
  }
  const codeBlock = document.getElementById("cypherCodeBlock");
  if (codeBlock) {
    codeBlock.innerHTML = `<code>${highlightCypherSyntax(currentQuery.cypher)}</code>`;
  }

  // 2. Render Hasil Data Riil (Live Result Table)
  renderNeo4jTable(currentQuery.result_preview);

  // 3. Render Penjelasan Kueri Graf
  if (explContainer) {
    if (currentQuery.explanation && currentQuery.explanation.length > 0) {
      explContainer.innerHTML = currentQuery.explanation.map(exp => `
        <div class="flex items-start space-x-2">
          <i class="fa-solid fa-angle-right text-indigo-500 text-[11px] mt-0.5 shrink-0"></i>
          <span>${exp}</span>
        </div>
      `).join("");
    } else {
      explContainer.innerHTML = `<span class="text-slate-400">Tidak ada catatan penjelasan khusus.</span>`;
    }
  }

  // 4. Sinkronkan seleksi graf visual
  highlightCanvasForQuery(currentQuery.id);
}

function renderNeo4jTable(preview) {
  const thead = document.getElementById("neo4jTableHead");
  const tbody = document.getElementById("neo4jTableBody");
  const badgeCount = document.getElementById("badgeTableCount");
  const summaryLabel = document.getElementById("tableSummaryLabel");

  if (!thead || !tbody) return;

  if (!preview || !preview.columns || preview.columns.length === 0) {
    thead.innerHTML = "";
    tbody.innerHTML = `<tr><td colspan="5" class="text-center py-6 text-slate-400">Tidak ada data hasil.</td></tr>`;
    if (badgeCount) badgeCount.textContent = "0";
    if (summaryLabel) summaryLabel.textContent = "0 Record";
    return;
  }

  if (badgeCount) badgeCount.textContent = preview.total_count !== undefined ? preview.total_count : preview.rows.length;
  if (summaryLabel) summaryLabel.textContent = preview.badge_label || `${preview.total_count || preview.rows.length} Record Ditemukan`;

  // Header Table - menyertakan kolom Relasi Visual
  thead.innerHTML = `<tr><th class="w-28 text-center">Relasi Visual</th>${preview.columns.map(col => `<th>${col}</th>`).join("")}</tr>`;

  // Body Table
  if (!preview.rows || preview.rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="${preview.columns.length + 1}" class="text-center py-6 text-slate-400">Tidak ada baris data yang cocok dengan kueri ini.</td></tr>`;
    return;
  }

  tbody.innerHTML = preview.rows.map(row => {
    const rowJsonStr = encodeURIComponent(JSON.stringify(row));
    const actionCell = `
      <td class="text-center">
        <button type="button" onclick="focusRelationFromTableRow('${rowJsonStr}')" class="px-2.5 py-1 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 hover:text-indigo-900 rounded-xl text-[10px] font-bold border border-indigo-200/90 shadow-2xs hover:shadow-xs inline-flex items-center space-x-1.5 transition active:scale-95 whitespace-nowrap cursor-pointer" title="Lihat diagram visual relasi graf untuk baris ini">
          <i class="fa-solid fa-diagram-project text-cyan-600 text-[10px]"></i>
          <span>Lihat Gambar Relasi</span>
        </button>
      </td>
    `;

    const cellsHtml = preview.columns.map(col => {
      let val = row[col] !== undefined && row[col] !== null ? String(row[col]) : "-";
      let cellHtml = val;

      if (val.startsWith("http://") || val.startsWith("https://")) {
        cellHtml = `<a href="${val}" target="_blank" class="inline-flex items-center space-x-1 text-indigo-600 hover:text-indigo-800 font-semibold underline truncate max-w-xs">
          <i class="fa-solid fa-arrow-up-right-from-square text-[9px] mr-1"></i>
          <span class="truncate">${val}</span>
        </a>`;
      } else if (val.includes("Mandatory Gap")) {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-100 text-rose-800 border border-rose-200">Mandatory Gap</span>`;
      } else if (val.includes("Preferred Gap")) {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200">Preferred Gap</span>`;
      } else if (val.startsWith("Level ")) {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">${val}</span>`;
      } else if (val.startsWith("Bobot ")) {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-violet-100 text-violet-800 border border-violet-200">${val}</span>`;
      } else if (val === "Mandatory") {
        cellHtml = `<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-50 text-rose-700 border border-rose-200">Mandatory</span>`;
      } else if (val === "Preferred") {
        cellHtml = `<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200">Preferred</span>`;
      } else if (val === "Evidence-Backed" || val === "Verified") {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200"><i class="fa-solid fa-shield-check mr-1 text-emerald-500"></i>${val}</span>`;
      } else if (val === "Self-Reported") {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700 border border-slate-200">${val}</span>`;
      } else if (val.endsWith("%")) {
        cellHtml = `<strong class="font-extrabold text-indigo-700 font-mono-tech">${val}</strong>`;
      } else if (val === "ACTIVE (UNIQUE)" || val === "ONLINE (FAST LOOKUP)" || val === "MERGE Idempotent") {
        cellHtml = `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200"><i class="fa-solid fa-circle-check mr-1 text-emerald-500"></i>${val}</span>`;
      }

      return `<td>${cellHtml}</td>`;
    }).join("");

    return `<tr>${actionCell}${cellsHtml}</tr>`;
  }).join("");
}

function focusRelationFromTableRow(encodedRow) {
  try {
    const row = JSON.parse(decodeURIComponent(encodedRow));
    const targetName = row["Keterampilan Hilang"] || row["Keterampilan Nilai Tambah"] || row["Keterampilan Cocok"] || row["Keterampilan Gap"] || row["Keterampilan"] || row["Skill ID"] || row["Posisi Rekomendasi"] || row["Simpul Target"];
    
    if (!targetName) return;

    // Cari node yang cocok pada kanvas
    let targetNode = canvasNodes.find(n => 
      (n.name && n.name.toLowerCase() === targetName.toLowerCase()) ||
      (n.id && targetName && n.id.toLowerCase().includes(targetName.toLowerCase())) ||
      (n.label && n.label.toLowerCase() === targetName.toLowerCase())
    );

    // Jika filter gap menyembunyikannya, buka semua node
    if (!targetNode && filterGraphGapOnly) {
      toggleGraphGapOnly();
      setTimeout(() => focusRelationFromTableRow(encodedRow), 150);
      return;
    }

    if (targetNode) {
      inspectGraphNode(targetNode, row);
      requestCanvasRedraw();
      
      // Gulir halus ke kartu relasi visual atau kanvas jika di layar kecil
      const visualCard = document.getElementById("neo4jVisualRelationCard");
      if (visualCard) {
        visualCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    } else {
      showAlert(`Simpul graf untuk "${targetName}" tidak terhubung langsung dengan model visual saat ini.`, "info");
    }
  } catch (err) {
    console.error("focusRelationFromTableRow error:", err);
  }
}

function highlightCanvasForQuery(queryId) {
  if (!canvasNodes || canvasNodes.length === 0) return;

  let targetNode = null;
  if (queryId === "gap_mandatory" || queryId === "gap_preferred") {
    targetNode = canvasNodes.find(n => n.type === "skill_gap");
  } else if (queryId === "matched_verified") {
    targetNode = canvasNodes.find(n => n.type === "skill_matched");
  } else if (queryId === "learning_path") {
    targetNode = canvasNodes.find(n => n.type === "resource") || canvasNodes.find(n => n.type === "skill_gap");
  } else if (queryId === "career_recommendation") {
    targetNode = canvasNodes.find(n => n.type === "role");
  } else {
    targetNode = canvasNodes.find(n => n.type === "skill_matched") || canvasNodes[0];
  }

  if (targetNode) {
    inspectGraphNode(targetNode);
  }

  requestCanvasRedraw();
}

function highlightCypherSyntax(rawCode) {
  if (!rawCode) return "";

  // 1. Escape HTML
  let escaped = rawCode
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Temporary token store to prevent nested regex replacement collision
  const tokens = [];
  const addToken = (html) => {
    const placeholder = `___TOK_${tokens.length}___`;
    tokens.push(html);
    return placeholder;
  };

  // 2. Tokenize Comments (// ...)
  escaped = escaped.replace(/(\/\/[^\n]*)/g, (match) => {
    return addToken(`<span class="cypher-comm">${match}</span>`);
  });

  // 3. Tokenize Strings ('...')
  escaped = escaped.replace(/('([^'\\]|\\.)*')/g, (match) => {
    return addToken(`<span class="cypher-str">${match}</span>`);
  });

  // 4. Tokenize Parameters ($variable)
  escaped = escaped.replace(/(\$[a-zA-Z0-9_]+)/g, (match) => {
    return addToken(`<span class="cypher-param">${match}</span>`);
  });

  // 5. Tokenize Node Labels (:User, :Skill, :JobRole, :LearningResource, :SkillAlias)
  escaped = escaped.replace(/(:[A-Z][a-zA-Z0-9_]+)/g, (match) => {
    return addToken(`<span class="cypher-lbl">${match}</span>`);
  });

  // 6. Tokenize Relationship Types ([:POSSESSES], [:REQUIRES], [:HAS_RESOURCE], [:HAS_ALIAS])
  escaped = escaped.replace(/(\[([a-zA-Z0-9_]*):([A-Z_]+)([^\]]*)\])/g, (match, full, relVar, relType, relProps) => {
    return addToken(`[${relVar}:<span class="cypher-rel">${relType}</span>${relProps}]`);
  });

  // 7. Tokenize Cypher Built-In Aggregation Functions
  const fnRegex = /\b(count|sum|avg|round|toFloat|coalesce|collect)\b/gi;
  escaped = escaped.replace(fnRegex, (match) => {
    return addToken(`<span class="cypher-fn">${match}</span>`);
  });

  // 8. Tokenize Cypher Core Keywords
  const kwRegex = /\b(MATCH|OPTIONAL MATCH|WHERE|AND|OR|NOT|EXISTS|NOT EXISTS|RETURN|WITH|ORDER BY|DESC|ASC|LIMIT|CREATE|MERGE|SET|CONSTRAINT|FOR|REQUIRE|IS UNIQUE|INDEX|ON|AS|DISTINCT|IF NOT EXISTS)\b/g;
  escaped = escaped.replace(kwRegex, (match) => {
    return addToken(`<span class="cypher-kw">${match}</span>`);
  });

  // 9. Tokenize Numbers
  escaped = escaped.replace(/\b(\d+(\.\d+)?)\b/g, (match) => {
    return addToken(`<span class="cypher-num">${match}</span>`);
  });

  // 10. Restore tokens in order
  for (let i = 0; i < tokens.length; i++) {
    escaped = escaped.replace(`___TOK_${i}___`, tokens[i]);
  }

  return escaped;
}

function copyCurrentCypherQuery() {
  const currentQuery = neo4jQueriesCache.find(q => q.id === activeNeo4jQueryId);
  if (!currentQuery) return;

  const icon = document.getElementById("copyCypherIcon");
  const label = document.getElementById("copyCypherLabel");

  const showSuccessState = () => {
    showAlert("Kueri Cypher berhasil disalin ke clipboard!", "success");
    if (icon) icon.className = "fa-solid fa-check text-xs text-emerald-600";
    if (label) {
      label.textContent = "Tersalin!";
      label.className = "text-emerald-700 font-extrabold";
    }
    setTimeout(() => {
      if (icon) icon.className = "fa-regular fa-copy text-xs";
      if (label) {
        label.textContent = "Salin Cypher";
        label.className = "";
      }
    }, 2000);
  };

  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(currentQuery.cypher).then(showSuccessState).catch(() => {
      fallbackCopyText(currentQuery.cypher, showSuccessState);
    });
  } else {
    fallbackCopyText(currentQuery.cypher, showSuccessState);
  }
}

function fallbackCopyText(text, callback) {
  const textArea = document.createElement("textarea");
  textArea.value = text;
  textArea.style.position = "fixed";
  textArea.style.left = "-999999px";
  document.body.appendChild(textArea);
  textArea.focus();
  textArea.select();
  try {
    document.execCommand("copy");
    if (callback) callback();
    else showAlert("Kueri Cypher berhasil disalin ke clipboard!", "success");
  } catch (err) {
    showAlert("Gagal menyalin kueri ke clipboard.", "error");
  }
  document.body.removeChild(textArea);
}

async function downloadFullCypherScript() {
  showAlert("Menyiapkan berkas ekspor Neo4j Knowledge Graph (.cypher)...", "info");
  try {
    const res = await apiFetch(`${API_BASE}/neo4j/export-cypher`);
    if (!res.ok) throw new Error("Gagal mengekspor skrip Cypher.");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "skillgap_knowledge_graph.cypher";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    showAlert(err.message, "error");
  }
}

// ----------------------------------------------------------------------------
// INTERACTIVE GRAPH CANVAS ENGINE (HTML5 Canvas + Drag/Drop + Tooltip + Resize)
// ----------------------------------------------------------------------------

// Metadata Visual Simpul (Ikon FontAwesome, Emoji / Glyph Canvas, Singkatan)
function getNodeVisualMeta(node) {
  if (!node) return { icon: "fa-solid fa-circle", glyph: "●", short: "NOD" };
  const nameLower = (node.name || "").toLowerCase().trim();
  const typeLower = (node.type || "").toLowerCase();

  if (typeLower === "user") {
    return { icon: "fa-solid fa-user-astronaut", glyph: "👤", short: "USER" };
  }
  if (typeLower === "role") {
    return { icon: "fa-solid fa-briefcase", glyph: "💼", short: "ROLE" };
  }
  if (typeLower === "resource") {
    return { icon: "fa-solid fa-book-bookmark", glyph: "📘", short: "MOD" };
  }

  // Pemetaan 29 Keterampilan Kanonis & Kategori Umum
  if (nameLower.includes("python")) return { icon: "fa-brands fa-python", glyph: "🐍", short: "PY" };
  if (nameLower.includes("fastapi")) return { icon: "fa-solid fa-bolt", glyph: "⚡", short: "FAS" };
  if (nameLower.includes("postgresql")) return { icon: "fa-solid fa-database", glyph: "🐘", short: "PG" };
  if (nameLower.includes("sql") && !nameLower.includes("no")) return { icon: "fa-solid fa-table", glyph: "🗄️", short: "SQL" };
  if (nameLower.includes("git")) return { icon: "fa-brands fa-git-alt", glyph: "🔀", short: "GIT" };
  if (nameLower.includes("docker")) return { icon: "fa-brands fa-docker", glyph: "🐳", short: "DOC" };
  if (nameLower.includes("redis")) return { icon: "fa-solid fa-server", glyph: "⚡", short: "RED" };
  if (nameLower.includes("api") || nameLower.includes("rest")) return { icon: "fa-solid fa-network-wired", glyph: "🌐", short: "API" };
  if (nameLower.includes("testing") || nameLower.includes("pytest") || nameLower.includes("jest")) return { icon: "fa-solid fa-vial-circle-check", glyph: "🧪", short: "TEST" };
  if (nameLower.includes("migration") || nameLower.includes("orm") || nameLower.includes("alembic")) return { icon: "fa-solid fa-arrow-right-arrow-left", glyph: "🔄", short: "ORM" };
  if (nameLower.includes("linux") || nameLower.includes("bash")) return { icon: "fa-solid fa-terminal", glyph: ">_", short: "LIN" };
  if (nameLower.includes("oop") || nameLower.includes("object-oriented")) return { icon: "fa-solid fa-cubes", glyph: "🧱", short: "OOP" };
  if (nameLower.includes("auth") || nameLower.includes("jwt") || nameLower.includes("security")) return { icon: "fa-solid fa-key", glyph: "🔐", short: "AUTH" };
  if (nameLower.includes("html")) return { icon: "fa-brands fa-html5", glyph: "📄", short: "HTML" };
  if (nameLower.includes("css") && !nameLower.includes("tailwind")) return { icon: "fa-brands fa-css3-alt", glyph: "🎨", short: "CSS" };
  if (nameLower.includes("javascript")) return { icon: "fa-brands fa-js", glyph: "📜", short: "JS" };
  if (nameLower.includes("react")) return { icon: "fa-brands fa-react", glyph: "⚛️", short: "REA" };
  if (nameLower.includes("responsive")) return { icon: "fa-solid fa-mobile-screen-button", glyph: "📱", short: "RWD" };
  if (nameLower.includes("tailwind")) return { icon: "fa-solid fa-wind", glyph: "🌊", short: "TW" };
  if (nameLower.includes("redux")) return { icon: "fa-solid fa-diagram-project", glyph: "🔀", short: "RDX" };
  if (nameLower.includes("pandas")) return { icon: "fa-solid fa-table-cells", glyph: "🐼", short: "PD" };
  if (nameLower.includes("clean") || nameLower.includes("cleaning")) return { icon: "fa-solid fa-broom", glyph: "🧹", short: "CLN" };
  if (nameLower.includes("statist")) return { icon: "fa-solid fa-chart-pie", glyph: "📊", short: "STAT" };
  if (nameLower.includes("visual") || nameLower.includes("seaborn") || nameLower.includes("matplotlib")) return { icon: "fa-solid fa-chart-column", glyph: "📈", short: "VIZ" };
  if (nameLower.includes("numpy")) return { icon: "fa-solid fa-square-root-variable", glyph: "🔢", short: "NP" };
  if (nameLower.includes("jupyter")) return { icon: "fa-solid fa-book-open", glyph: "📓", short: "NB" };
  if (nameLower.includes("etl") || nameLower.includes("pipeline")) return { icon: "fa-solid fa-gears", glyph: "⚙️", short: "ETL" };

  return { icon: "fa-solid fa-microchip", glyph: "💠", short: node.name ? node.name.substring(0, 3).toUpperCase() : "SKL" };
}

// Utilitas Geometri & Warna Kanvas
function drawCanvasRoundRect(ctx, x, y, width, height, radius) {
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + width - radius, y);
  ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
  ctx.lineTo(x + width, y + height - radius);
  ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
  ctx.lineTo(x + radius, y + height);
  ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

function adjustHexColor(col, amt) {
  let usePound = false;
  if (col[0] === "#") {
    col = col.slice(1);
    usePound = true;
  }
  let num = parseInt(col, 16);
  if (isNaN(num)) return col;
  let r = (num >> 16) + amt;
  let b = ((num >> 8) & 0x00FF) + amt;
  let g = (num & 0x0000FF) + amt;
  r = Math.min(255, Math.max(0, r));
  b = Math.min(255, Math.max(0, b));
  g = Math.min(255, Math.max(0, g));
  return (usePound ? "#" : "") + (g | (b << 8) | (r << 16)).toString(16).padStart(6, "0");
}

function initNeo4jCanvasGraph(graphData, resetPositions = true, isFullscreen = false) {
  const canvasId = isFullscreen ? "neo4jCanvasFullscreen" : "neo4jCanvas";
  const canvas = document.getElementById(canvasId);
  if (!canvas || !graphData) return;

  const ctx = canvas.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  const container = canvas.parentElement;
  const width = container ? container.clientWidth : (canvas.clientWidth || 540);
  const height = isFullscreen ? (container ? container.clientHeight : 600) : 520;

  canvas.width = width * dpr;
  canvas.height = height * dpr;
  ctx.scale(dpr, dpr);

  if (!isFullscreen) {
    setupCanvasResizeObserver(canvas);
  }

  const rawNodes = filterGraphGapOnly 
    ? graphData.nodes.filter(n => n.type === "user" || n.type === "role" || n.type === "skill_gap" || n.type === "resource")
    : graphData.nodes;

  if (resetPositions || canvasNodes.length === 0) {
    canvasNodes = [];
    const userNode = rawNodes.find(n => n.type === "user");
    const roleNode = rawNodes.find(n => n.type === "role");
    const matchedSkills = rawNodes.filter(n => n.type === "skill_matched");
    const gapSkills = rawNodes.filter(n => n.type === "skill_gap");
    const extraSkills = rawNodes.filter(n => n.type === "skill_extra");
    const resourceNodes = rawNodes.filter(n => n.type === "resource");

    // 1. Simpul User di sebelah kiri
    if (userNode) {
      canvasNodes.push({
        ...userNode,
        x: Math.max(45, width * 0.10),
        y: height * 0.5,
        radius: 22,
        labelShort: "USER"
      });
    }

    // 2. Simpul Role di sebelah kanan
    if (roleNode) {
      canvasNodes.push({
        ...roleNode,
        x: Math.min(width - 55, width * 0.88),
        y: height * 0.5,
        radius: 24,
        labelShort: "ROLE"
      });
    }

    // 3. Kolom A: Keterampilan Cocok (Matched Skills - Sky Blue)
    // Diletakkan di kolom kiri-tengah dengan spasi vertikal sangat leluasa
    const mCount = matchedSkills.length;
    matchedSkills.forEach((s, idx) => {
      const yPos = mCount <= 1 ? height * 0.5 : 65 + (idx / (mCount - 1)) * (height - 130);
      canvasNodes.push({
        ...s,
        x: width * 0.30,
        y: yPos,
        radius: 16,
        labelShort: getNodeVisualMeta(s).short
      });
    });

    // 4. Kolom B: Kesenjangan Kompetensi (Gap Skills - Rose Red)
    // Diletakkan di kolom tengah-kanan dengan jarak vertikal teratur
    const gCount = gapSkills.length;
    gapSkills.forEach((s, idx) => {
      const yPos = gCount <= 1 ? height * 0.5 : 55 + (idx / (gCount - 1)) * (height - 110);
      canvasNodes.push({
        ...s,
        x: width * 0.53,
        y: yPos,
        radius: 16,
        labelShort: getNodeVisualMeta(s).short
      });
    });

    // Keterampilan ekstra non-target jika ada
    extraSkills.forEach((s, idx) => {
      canvasNodes.push({
        ...s,
        x: width * 0.42,
        y: 45 + (idx * 45),
        radius: 14,
        labelShort: getNodeVisualMeta(s).short
      });
    });

    // 5. Kolom C: Simpul Resource Belajar diletakkan berdampingan langsung dengan parent gap skill-nya
    const rawEdges = graphData.edges || [];
    const skillToResMap = {};
    rawEdges.forEach(e => {
      if (e.type === "HAS_RESOURCE") {
        if (!skillToResMap[e.source]) skillToResMap[e.source] = [];
        skillToResMap[e.source].push(e.target);
      }
    });

    resourceNodes.forEach((r, idx) => {
      const parentSkillId = Object.keys(skillToResMap).find(sId => skillToResMap[sId].includes(r.id));
      const parentSkill = canvasNodes.find(n => n.id === parentSkillId);

      let rY = 60 + (idx / Math.max(1, resourceNodes.length - 1)) * (height - 120);
      if (parentSkill) {
        const siblings = skillToResMap[parentSkillId] || [];
        const sibIdx = siblings.indexOf(r.id);
        const sibOffset = siblings.length > 1 ? (sibIdx === 0 ? -15 : 15) : 0;
        rY = Math.max(35, Math.min(height - 35, parentSkill.y + sibOffset));
      }

      canvasNodes.push({
        ...r,
        x: Math.min(width - 70, width * 0.73),
        y: rY,
        radius: 12,
        labelShort: "MOD"
      });
    });
  }

  // Filter relasi aktif
  const activeNodeIds = new Set(canvasNodes.map(n => n.id));
  canvasEdges = graphData.edges.filter(e => activeNodeIds.has(e.source) && activeNodeIds.has(e.target));

  setupCanvasEvents(canvas, isFullscreen);
  drawNeo4jCanvas(ctx, width, height, isFullscreen);
}

function setupCanvasResizeObserver(canvas) {
  if (canvas._hasResizeObserver) return;
  canvas._hasResizeObserver = true;

  if (window.ResizeObserver && canvas.parentElement) {
    canvasResizeObserver = new ResizeObserver(() => {
      if (neo4jGraphDataCache) {
        initNeo4jCanvasGraph(neo4jGraphDataCache, false, false);
      }
    });
    canvasResizeObserver.observe(canvas.parentElement);
  }
}

function setupCanvasEvents(canvas, isFullscreen = false) {
  const listenerKey = isFullscreen ? "_hasNeo4jListenersFS" : "_hasNeo4jListeners";
  if (canvas[listenerKey]) return;
  canvas[listenerKey] = true;

  const tooltipId = isFullscreen ? "canvasTooltipFullscreen" : "canvasTooltip";
  const tooltip = document.getElementById(tooltipId);

  const getCanvasMousePos = (evt) => {
    const rect = canvas.getBoundingClientRect();
    return {
      x: evt.clientX - rect.left,
      y: evt.clientY - rect.top
    };
  };

  canvas.addEventListener("mousedown", (e) => {
    const pos = getCanvasMousePos(e);
    const clicked = findNodeAtPos(pos.x, pos.y);
    if (clicked) {
      draggedNode = clicked;
      isCanvasDragging = true;
      dragOffset.x = pos.x - clicked.x;
      dragOffset.y = pos.y - clicked.y;
      inspectGraphNode(clicked);
      requestCanvasRedraw();
    } else {
      // Klik di area kosong membatalkan fokus spotlight
      if (selectedCanvasNode) {
        selectedCanvasNode = null;
        requestCanvasRedraw();
      }
    }
  });

  window.addEventListener("mousemove", (e) => {
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    if (isCanvasDragging && draggedNode) {
      draggedNode.x = Math.max(25, Math.min(canvas.clientWidth - 25, x - dragOffset.x));
      draggedNode.y = Math.max(25, Math.min(canvas.clientHeight - 25, y - dragOffset.y));
      requestCanvasRedraw();
      return;
    }

    if (x >= 0 && x <= canvas.clientWidth && y >= 0 && y <= canvas.clientHeight) {
      const hovered = findNodeAtPos(x, y);
      if (hovered !== hoveredNode) {
        hoveredNode = hovered;
        canvas.style.cursor = hovered ? "grab" : "crosshair";
        requestCanvasRedraw();

        if (hovered && tooltip) {
          const visual = getNodeVisualMeta(hovered);
          tooltip.classList.remove("hidden");
          tooltip.style.left = `${Math.min(canvas.clientWidth - 210, hovered.x + 18)}px`;
          tooltip.style.top = `${Math.min(canvas.clientHeight - 110, hovered.y - 20)}px`;
          tooltip.innerHTML = `
            <div class="flex items-center space-x-1.5 font-bold text-cyan-300">
              <span>${visual.glyph}</span>
              <span>${hovered.name}</span>
            </div>
            <div class="text-[10px] text-slate-300 mt-1">Tipe: <span class="capitalize text-white font-semibold">${hovered.type.replace('_', ' ')}</span></div>
            ${hovered.category ? `<div class="text-[10px] text-slate-400">Kategori: ${hovered.category}</div>` : ''}
            ${hovered.level !== undefined && hovered.level > 0 ? `<div class="text-[10px] text-emerald-400 font-semibold">Tingkat Penguasaan: Level ${hovered.level}</div>` : ''}
            ${hovered.importance ? `<div class="text-[10px] text-amber-400 font-semibold">Persyaratan: ${hovered.importance}</div>` : ''}
          `;
        } else if (tooltip) {
          tooltip.classList.add("hidden");
        }
      }
    } else {
      if (tooltip) tooltip.classList.add("hidden");
      if (hoveredNode) {
        hoveredNode = null;
        requestCanvasRedraw();
      }
    }
  });

  window.addEventListener("mouseup", () => {
    isCanvasDragging = false;
    draggedNode = null;
  });
}

function findNodeAtPos(x, y) {
  for (let i = canvasNodes.length - 1; i >= 0; i--) {
    const node = canvasNodes[i];
    const dist = Math.hypot(x - node.x, y - node.y);
    if (dist <= node.radius + 8) {
      return node;
    }
  }
  return null;
}

function requestCanvasRedraw() {
  if (canvasAnimFrame) cancelAnimationFrame(canvasAnimFrame);
  canvasAnimFrame = requestAnimationFrame(() => {
    // Redraw regular canvas
    const canvas = document.getElementById("neo4jCanvas");
    if (canvas) {
      const ctx = canvas.getContext("2d");
      drawNeo4jCanvas(ctx, canvas.clientWidth, canvas.clientHeight, false);
    }
    // Redraw fullscreen canvas if active
    const fsCanvas = document.getElementById("neo4jCanvasFullscreen");
    const fsModal = document.getElementById("neo4jFullscreenModal");
    if (fsCanvas && fsModal && !fsModal.classList.contains("hidden")) {
      const fsCtx = fsCanvas.getContext("2d");
      drawNeo4jCanvas(fsCtx, fsCanvas.clientWidth, fsCanvas.clientHeight, true);
    }
  });
}

function drawNeo4jCanvas(ctx, width, height, isFullscreen = false) {
  ctx.clearRect(0, 0, width, height);

  // Subtle futuristic background grid
  ctx.strokeStyle = "rgba(30, 41, 59, 0.4)";
  ctx.lineWidth = 1;
  const gridSize = 26;
  for (let x = 0; x < width; x += gridSize) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, height);
    ctx.stroke();
  }
  for (let y = 0; y < height; y += gridSize) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }

  const nodeMap = new Map(canvasNodes.map(n => [n.id, n]));

  // Logika Spotlight Fokus Relasi
  const focusedNode = selectedCanvasNode;
  const highlightedNodeIds = new Set();
  const highlightedEdgeIndices = new Set();

  if (focusedNode) {
    highlightedNodeIds.add(focusedNode.id);
    canvasEdges.forEach((e, idx) => {
      if (e.source === focusedNode.id || e.target === focusedNode.id) {
        highlightedNodeIds.add(e.source);
        highlightedNodeIds.add(e.target);
        highlightedEdgeIndices.add(idx);
      }
    });
  }

  // 1. Gambar Edges (Relasi Antar Simpul)
  canvasEdges.forEach((edge, idx) => {
    const sourceNode = nodeMap.get(edge.source);
    const targetNode = nodeMap.get(edge.target);
    if (!sourceNode || !targetNode) return;

    const isHighlighted = focusedNode ? highlightedEdgeIndices.has(idx) : false;
    const isDimmed = focusedNode ? !isHighlighted : false;

    ctx.save();
    ctx.globalAlpha = isDimmed ? 0.15 : (isHighlighted ? 1.0 : 0.7);

    ctx.beginPath();
    if (edge.dashed) {
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = edge.type === "HAS_RESOURCE" ? "#f59e0b" : "#f43f5e";
    } else {
      ctx.setLineDash([]);
      ctx.strokeStyle = edge.type === "POSSESSES" ? "#6366f1" : "#10b981";
    }

    ctx.lineWidth = isHighlighted ? 3 : (edge.weight && edge.weight > 1 ? 2 : 1.2);
    if (isHighlighted) {
      ctx.shadowColor = ctx.strokeStyle;
      ctx.shadowBlur = 12;
    }

    ctx.moveTo(sourceNode.x, sourceNode.y);
    ctx.lineTo(targetNode.x, targetNode.y);
    ctx.stroke();
    ctx.setLineDash([]);

    // Panah Arah Relasi
    const midX = (sourceNode.x + targetNode.x) / 2;
    const midY = (sourceNode.y + targetNode.y) / 2;
    const angle = Math.atan2(targetNode.y - sourceNode.y, targetNode.x - sourceNode.x);

    ctx.save();
    ctx.translate(midX, midY);
    ctx.rotate(angle);
    ctx.fillStyle = ctx.strokeStyle;
    ctx.beginPath();
    ctx.moveTo(isHighlighted ? 7 : 5, 0);
    ctx.lineTo(isHighlighted ? -5 : -4, isHighlighted ? -4.5 : -3.5);
    ctx.lineTo(isHighlighted ? -5 : -4, isHighlighted ? 4.5 : 3.5);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    ctx.restore();
  });

  // 2. Gambar Simpul (Nodes) dengan Ikon Grafis & Label Badge
  canvasNodes.forEach(node => {
    const isHovered = hoveredNode === node;
    const isSelected = selectedCanvasNode === node;
    const isHighlighted = focusedNode ? highlightedNodeIds.has(node.id) : false;
    const isDimmed = focusedNode ? !isHighlighted : false;

    ctx.save();
    ctx.globalAlpha = isDimmed ? 0.22 : 1.0;

    const visual = getNodeVisualMeta(node);
    const r = node.radius + (isHovered || isSelected ? 3 : 0);

    // Lingkaran simpul dengan gradien radial 3D
    ctx.beginPath();
    ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
    
    const grad = ctx.createRadialGradient(node.x - r * 0.35, node.y - r * 0.35, 1, node.x, node.y, r);
    grad.addColorStop(0, adjustHexColor(node.color, 45));
    grad.addColorStop(0.7, node.color);
    grad.addColorStop(1, adjustHexColor(node.color, -35));
    ctx.fillStyle = grad;

    ctx.shadowColor = isHovered || isSelected ? "#38bdf8" : node.color;
    ctx.shadowBlur = isHovered || isSelected ? 22 : (isHighlighted ? 16 : 8);
    ctx.fill();

    // Border simpul
    ctx.strokeStyle = isSelected ? "#ffffff" : (isHighlighted ? "#7dd3fc" : "rgba(255, 255, 255, 0.88)");
    ctx.lineWidth = isSelected ? 3 : (isHovered ? 2.5 : 1.5);
    ctx.stroke();

    // Gambar Ikon / Glyph Teknologi di Pusat Simpul
    ctx.shadowBlur = 0;
    ctx.fillStyle = "#ffffff";
    const glyphSize = r >= 20 ? 15 : (r >= 15 ? 12 : 9);
    ctx.font = `${glyphSize}px "Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(visual.glyph, node.x, node.y);

    // Gambar Label Badge Pill di Bawah Simpul (Mencegah Tabrakan Teks)
    const maxChars = width < 480 ? 12 : 16;
    const labelText = node.name.length > maxChars ? node.name.substring(0, maxChars - 2) + "…" : node.name;
    ctx.font = isHovered || isSelected ? "bold 10px sans-serif" : "9px sans-serif";
    const textMetrics = ctx.measureText(labelText);
    const pillW = Math.max(textMetrics.width + 12, 36);
    const pillH = 16;
    const pillX = node.x - pillW / 2;
    const pillY = node.y + r + 4;

    // Background Badge Pill Gelap agar Teks Sangat Jelas Terbaca
    ctx.fillStyle = isHovered || isSelected ? "rgba(15, 23, 42, 0.96)" : "rgba(11, 19, 43, 0.90)";
    ctx.strokeStyle = isHovered || isSelected ? "#38bdf8" : "rgba(100, 116, 139, 0.55)";
    ctx.lineWidth = 1;
    
    drawCanvasRoundRect(ctx, pillX, pillY, pillW, pillH, 4);
    ctx.fill();
    ctx.stroke();

    // Teks Label Nama Simpul
    ctx.fillStyle = isHovered || isSelected ? "#38bdf8" : (isHighlighted ? "#ffffff" : "#cbd5e1");
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(labelText, node.x, pillY + pillH / 2);

    ctx.restore();
  });
}

function inspectGraphNode(node, rowData = null) {
  selectedCanvasNode = node;
  const typeBadge = document.getElementById("inspectNodeType");
  const bodyEl = document.getElementById("inspectNodeBody");

  if (typeBadge) {
    typeBadge.textContent = node.type.toUpperCase();
    typeBadge.className = `px-2 py-0.5 rounded-full text-[10px] font-bold ${
      node.type === "skill_gap" ? "bg-rose-100 text-rose-800" :
      node.type === "skill_matched" ? "bg-sky-100 text-sky-800" :
      node.type === "role" ? "bg-emerald-100 text-emerald-800" :
      node.type === "resource" ? "bg-amber-100 text-amber-800" : "bg-indigo-100 text-indigo-800"
    }`;
  }

  let cypherPattern = "";
  if (node.type === "user") {
    cypherPattern = `(:User {id: 1, name: '${node.name}'})`;
  } else if (node.type === "role") {
    cypherPattern = `(:JobRole {title: '${node.name}'})`;
  } else if (node.type === "resource") {
    cypherPattern = `(:LearningResource {title: '${node.name}'})`;
  } else {
    cypherPattern = `(:Skill {id: '${node.id.replace("skill_", "")}', canonical_name: '${node.name}'})`;
  }

  if (bodyEl) {
    const visual = getNodeVisualMeta(node);
    bodyEl.innerHTML = `
      <div class="space-y-1.5 pt-1">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-1.5 font-bold text-slate-900 text-xs">
            <span class="text-sm">${visual.glyph}</span>
            <span>${node.name}</span>
          </div>
          <span class="text-[10px] font-mono-tech text-slate-500">${node.id}</span>
        </div>
        ${node.category ? `<div class="text-[11px] text-slate-600">Kategori: <strong>${node.category}</strong></div>` : ''}
        ${node.level !== undefined && node.level > 0 ? `<div class="text-[11px] text-emerald-700 font-semibold">Tingkat Penguasaan Mahasiswa: Level ${node.level}</div>` : ''}
        ${node.importance ? `<div class="text-[11px] text-indigo-700 font-semibold">Kebutuhan Posisi: ${node.importance}</div>` : ''}
        <div class="mt-2 pt-2 border-t border-slate-200">
          <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wide block mb-1">Pola Simpul Neo4j Cypher:</span>
          <code class="text-[10px] font-mono-tech text-indigo-950 bg-indigo-50 border border-indigo-200/80 px-2 py-1 rounded-md block break-all">${cypherPattern}</code>
        </div>
      </div>
    `;
  }

  // Tampilkan Kartu Visual Relasi Graf dengan gambar diagram lengkap
  renderVisualRelationCard(node, rowData);
}

// ----------------------------------------------------------------------------
// KARTU VISUAL GAMBAR RELASI (Visual Graph Relation Diagram Card)
// ----------------------------------------------------------------------------
function renderVisualRelationCard(node, rowData = null) {
  const card = document.getElementById("neo4jVisualRelationCard");
  const cardBody = document.getElementById("visualRelationCardBody");
  const cardTitle = document.getElementById("visualRelationCardTitle");
  const cardBadge = document.getElementById("visualRelationCardBadge");
  if (!card || !cardBody) return;

  card.classList.remove("hidden");
  
  const user = canvasNodes.find(n => n.type === "user") || { name: "Mahasiswa (User)", id: "user_1" };
  const role = canvasNodes.find(n => n.type === "role") || { name: "Target Role", id: "role_1" };
  const visual = getNodeVisualMeta(node);

  let typeBadgeText = "Simpul Graf";
  let typeBadgeClass = "bg-indigo-950 text-indigo-300 border-indigo-800";
  if (node.type === "skill_gap") {
    typeBadgeText = "Kesenjangan (Skill Gap)";
    typeBadgeClass = "bg-rose-950 text-rose-300 border-rose-800";
  } else if (node.type === "skill_matched") {
    typeBadgeText = "Keterampilan Cocok (Matched)";
    typeBadgeClass = "bg-sky-950 text-sky-300 border-sky-800";
  } else if (node.type === "resource") {
    typeBadgeText = "Bahan Ajar Terkurasi";
    typeBadgeClass = "bg-amber-950 text-amber-300 border-amber-800";
  }

  if (cardTitle) cardTitle.textContent = `Diagram Relasi: ${node.name}`;
  if (cardBadge) {
    cardBadge.textContent = typeBadgeText;
    cardBadge.className = `text-[10px] font-bold px-2 py-0.5 rounded-full border ${typeBadgeClass}`;
  }

  // Kumpulkan modul belajar terhubung
  const attachedResources = canvasEdges
    .filter(e => e.source === node.id && e.type === "HAS_RESOURCE")
    .map(e => canvasNodes.find(n => n.id === e.target))
    .filter(Boolean);

  let relationDiagramHtml = "";

  if (node.type.startsWith("skill_")) {
    const isGap = node.type === "skill_gap";
    const userRelText = isGap ? "BELUM MEMILIKI" : `MEMILIKI (Level ${node.level || 1})`;
    const userRelColor = isGap ? "text-rose-400" : "text-sky-400";
    const userLineColor = isGap ? "from-indigo-500 to-rose-500" : "from-indigo-500 to-sky-500";
    const roleRelText = `DIBUTUHKAN (${node.importance || 'Mandatory'})`;
    const roleLineColor = isGap ? "from-rose-500 to-emerald-500" : "from-sky-500 to-emerald-500";

    relationDiagramHtml = `
      <!-- Alur Diagram Relasi 3-Simpul: User -> Skill <- Role -->
      <div class="p-3 bg-slate-950/80 rounded-xl border border-slate-800 flex flex-col md:flex-row items-center justify-between gap-3 overflow-x-auto shadow-inner">
        
        <!-- Simpul 1: User -->
        <div class="flex flex-col items-center text-center min-w-[85px]">
          <div class="w-12 h-12 rounded-2xl bg-indigo-950 border-2 border-indigo-500 flex items-center justify-center text-indigo-400 shadow-md text-xl">
            <i class="fa-solid fa-user-astronaut"></i>
          </div>
          <span class="text-xs font-bold mt-1.5 text-white truncate max-w-[95px]">${user.name}</span>
          <span class="text-[9px] text-indigo-400 font-medium">Mahasiswa</span>
        </div>

        <!-- Panah Relasi 1: User ke Skill -->
        <div class="flex flex-col items-center flex-1 min-w-[100px] px-1 text-center">
          <span class="text-[9px] font-bold ${userRelColor} font-mono tracking-tight">${userRelText}</span>
          <div class="w-full flex items-center my-1">
            <div class="h-0.5 w-full bg-gradient-to-r ${userLineColor}"></div>
            <i class="fa-solid fa-chevron-right text-[10px] -ml-1 ${isGap ? 'text-rose-500' : 'text-sky-500'}"></i>
          </div>
          <span class="text-[9px] text-slate-400 font-mono">[:POSSESSES]</span>
        </div>

        <!-- Simpul 2: Skill Focus -->
        <div class="flex flex-col items-center text-center min-w-[100px]">
          <div class="w-14 h-14 rounded-2xl ${isGap ? 'bg-rose-950/80 border-2 border-rose-500 text-rose-400' : 'bg-sky-950/80 border-2 border-sky-500 text-sky-400'} flex items-center justify-center shadow-lg text-2xl relative">
            <i class="${visual.icon}"></i>
            <span class="absolute -top-1.5 -right-1.5 text-xs">${visual.glyph}</span>
          </div>
          <span class="text-xs font-extrabold mt-1.5 text-white truncate max-w-[110px]">${node.name}</span>
          <span class="text-[9px] ${isGap ? 'text-rose-400' : 'text-sky-400'} font-semibold">${node.category || 'Skill'}</span>
        </div>

        <!-- Panah Relasi 2: Role ke Skill -->
        <div class="flex flex-col items-center flex-1 min-w-[100px] px-1 text-center">
          <span class="text-[9px] font-bold text-emerald-400 font-mono tracking-tight">${roleRelText}</span>
          <div class="w-full flex items-center my-1">
            <i class="fa-solid fa-chevron-left text-[10px] -mr-1 ${isGap ? 'text-rose-500' : 'text-sky-500'}"></i>
            <div class="h-0.5 w-full bg-gradient-to-l ${roleLineColor}"></div>
          </div>
          <span class="text-[9px] text-slate-400 font-mono">[:REQUIRES]</span>
        </div>

        <!-- Simpul 3: Job Role -->
        <div class="flex flex-col items-center text-center min-w-[85px]">
          <div class="w-12 h-12 rounded-2xl bg-emerald-950 border-2 border-emerald-500 flex items-center justify-center text-emerald-400 shadow-md text-xl">
            <i class="fa-solid fa-briefcase"></i>
          </div>
          <span class="text-xs font-bold mt-1.5 text-white truncate max-w-[95px]">${role.name}</span>
          <span class="text-[9px] text-emerald-400 font-medium">Target Role</span>
        </div>

      </div>
    `;
  } else if (node.type === "resource") {
    // Alur Relasi Materi: Skill -> Learning Resource
    const parentEdge = canvasEdges.find(e => e.target === node.id);
    const parentSkill = parentEdge ? canvasNodes.find(n => n.id === parentEdge.source) : null;

    relationDiagramHtml = `
      <div class="p-3 bg-slate-950/80 rounded-xl border border-slate-800 flex items-center justify-between gap-3 overflow-x-auto shadow-inner">
        <!-- Parent Skill -->
        <div class="flex flex-col items-center text-center min-w-[90px]">
          <div class="w-12 h-12 rounded-2xl bg-rose-950 border-2 border-rose-500 flex items-center justify-center text-rose-400 shadow-md text-xl">
            <i class="${parentSkill ? getNodeVisualMeta(parentSkill).icon : 'fa-solid fa-code'}"></i>
          </div>
          <span class="text-xs font-bold mt-1 text-white">${parentSkill ? parentSkill.name : 'Skill'}</span>
          <span class="text-[9px] text-rose-400">Target Kesenjangan</span>
        </div>

        <!-- Arrow -->
        <div class="flex flex-col items-center flex-1 min-w-[120px] text-center">
          <span class="text-[9px] font-bold text-amber-400 font-mono">MEMILIKI MATERI (HAS_RESOURCE)</span>
          <div class="w-full flex items-center my-1">
            <div class="h-0.5 w-full bg-gradient-to-r from-rose-500 to-amber-500"></div>
            <i class="fa-solid fa-chevron-right text-[10px] -ml-1 text-amber-500"></i>
          </div>
          <span class="text-[9px] text-slate-400 font-mono">${node.importance || 'Bahan Ajar'}</span>
        </div>

        <!-- Resource -->
        <div class="flex flex-col items-center text-center min-w-[90px]">
          <div class="w-12 h-12 rounded-2xl bg-amber-950 border-2 border-amber-500 flex items-center justify-center text-amber-400 shadow-md text-xl">
            <i class="fa-solid fa-book-bookmark"></i>
          </div>
          <span class="text-xs font-bold mt-1 text-white truncate max-w-[120px]">${node.name}</span>
          <span class="text-[9px] text-amber-400">Modul Terkurasi</span>
        </div>
      </div>
    `;
  } else {
    // User or Role node
    relationDiagramHtml = `
      <div class="p-3 bg-slate-950/80 rounded-xl border border-slate-800 flex items-center space-x-3 text-xs">
        <div class="w-12 h-12 rounded-2xl bg-indigo-950 border-2 border-indigo-500 flex items-center justify-center text-indigo-400 shadow-md text-xl shrink-0">
          <i class="${visual.icon}"></i>
        </div>
        <div>
          <div class="font-bold text-white text-sm">${node.name}</div>
          <div class="text-[11px] text-slate-400">${node.category || node.type}</div>
          <div class="text-[10px] text-cyan-300 font-mono mt-1">Simpul entitas primer dalam Knowledge Graph.</div>
        </div>
      </div>
    `;
  }

  // Modul belajar jika ada
  let resourcesHtml = "";
  if (attachedResources.length > 0) {
    resourcesHtml = `
      <div class="pt-2 border-t border-slate-800">
        <span class="text-[10px] font-extrabold text-amber-400 uppercase tracking-wider flex items-center space-x-1.5 mb-2">
          <i class="fa-solid fa-graduation-cap"></i>
          <span>Modul Pembelajaran Terhubung (${attachedResources.length}):</span>
        </span>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
          ${attachedResources.map(r => `
            <div class="p-2.5 rounded-xl bg-slate-900 border border-amber-500/30 flex items-start space-x-2.5">
              <div class="w-7 h-7 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center text-xs shrink-0 mt-0.5">
                <i class="fa-solid fa-book-open"></i>
              </div>
              <div class="min-w-0 flex-1">
                <div class="text-xs font-bold text-white truncate">${r.name}</div>
                <div class="text-[10px] text-slate-400 flex items-center space-x-2 mt-0.5">
                  <span>${r.category || 'Tutorial'}</span>
                  <span>•</span>
                  <span class="text-amber-400 font-semibold">${r.importance || 'Standard'}</span>
                </div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>
    `;
  }

  // Cypher match snippet
  let cypherPattern = "";
  if (node.type === "skill_gap") {
    cypherPattern = `MATCH (u:User {id: 1}), (r:JobRole {title: '${role.name}'})-[req:REQUIRES]->(s:Skill {canonical_name: '${node.name}'})\nWHERE NOT (u)-[:POSSESSES]->(s)\nRETURN u, s, req, r;`;
  } else if (node.type === "skill_matched") {
    cypherPattern = `MATCH (u:User {id: 1})-[p:POSSESSES]->(s:Skill {canonical_name: '${node.name}'})<-[req:REQUIRES]-(r:JobRole {title: '${role.name}'})\nRETURN u, p, s, req, r;`;
  } else if (node.type === "resource") {
    cypherPattern = `MATCH (s:Skill)-[h:HAS_RESOURCE]->(res:LearningResource {title: '${node.name}'})\nRETURN s, h, res;`;
  } else {
    cypherPattern = `MATCH (n:${node.type === 'user' ? 'User' : 'JobRole'} {name: '${node.name}'}) RETURN n;`;
  }

  cardBody.innerHTML = `
    ${relationDiagramHtml}
    ${resourcesHtml}
    <div class="pt-2 border-t border-slate-800">
      <div class="flex items-center justify-between mb-1">
        <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wide">Pola Relasi Cypher:</span>
        <button type="button" onclick="copySpecificCypherText('${encodeURIComponent(cypherPattern)}')" class="text-[9px] text-cyan-400 hover:text-cyan-300 font-bold underline cursor-pointer">Salin Pola</button>
      </div>
      <code class="text-[10px] font-mono-tech text-cyan-300 bg-slate-950 border border-slate-800 px-2.5 py-1.5 rounded-lg block overflow-x-auto whitespace-pre">${cypherPattern}</code>
    </div>
  `;
}

function copySpecificCypherText(encodedText) {
  const text = decodeURIComponent(encodedText);
  navigator.clipboard.writeText(text).then(() => {
    showAlert("Pola Cypher relasi berhasil disalin ke clipboard!", "success");
  });
}

// ----------------------------------------------------------------------------
// UNDUH GAMBAR GRAF PNG & MODAL FULLSCREEN
// ----------------------------------------------------------------------------
function downloadNeo4jGraphPNG(isFullscreen = false) {
  const canvasId = isFullscreen ? "neo4jCanvasFullscreen" : "neo4jCanvas";
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const exportCanvas = document.createElement("canvas");
  const dpr = 2; // Resolusi ganda (retina / 2x crisp)
  const w = canvas.clientWidth || 600;
  const h = canvas.clientHeight || 520;
  exportCanvas.width = w * dpr;
  exportCanvas.height = h * dpr;
  const ctx = exportCanvas.getContext("2d");
  ctx.scale(dpr, dpr);

  // Background gelap solid
  ctx.fillStyle = "#070d19";
  ctx.fillRect(0, 0, w, h);

  // Watermark Header
  ctx.fillStyle = "#38bdf8";
  ctx.font = "bold 13px sans-serif";
  ctx.fillText("SkillGap Analyzer — Neo4j Knowledge Graph Model", 20, 26);
  ctx.fillStyle = "#94a3b8";
  ctx.font = "10px sans-serif";
  ctx.fillText(`Role Target: ${neo4jGraphDataCache ? neo4jGraphDataCache.role_title : "Career Target"} • Topologi Model Relasi Interaktif`, 20, 42);

  // Gambar graf
  drawNeo4jCanvas(ctx, w, h, isFullscreen);

  // Trigger download file PNG
  const link = document.createElement("a");
  const roleSlug = neo4jGraphDataCache ? neo4jGraphDataCache.role_title.toLowerCase().replace(/\s+/g, "_") : "graf";
  link.download = `neo4j-topologi-relasi-${roleSlug}.png`;
  link.href = exportCanvas.toDataURL("image/png");
  link.click();
  showAlert("Gambar diagram topologi graf berhasil diunduh sebagai PNG resolusi tinggi!", "success");
}

function openNeo4jFullscreenModal() {
  const modal = document.getElementById("neo4jFullscreenModal");
  if (!modal) return;
  modal.classList.remove("hidden");

  // Inisialisasi kanvas resolusi tinggi pada modal
  setTimeout(() => {
    if (neo4jGraphDataCache) {
      initNeo4jCanvasGraph(neo4jGraphDataCache, false, true);
    }
  }, 50);
}

function closeNeo4jFullscreenModal() {
  const modal = document.getElementById("neo4jFullscreenModal");
  if (modal) modal.classList.add("hidden");
  // Pastikan kanvas utama tetap ter-render
  requestCanvasRedraw();
}

function resetNeo4jGraphZoom() {
  if (neo4jGraphDataCache) {
    initNeo4jCanvasGraph(neo4jGraphDataCache, true, false);
    showAlert("Tampilan visual graf di-reset ke posisi default.", "info");
  }
}

function toggleGraphGapOnly() {
  filterGraphGapOnly = !filterGraphGapOnly;
  const btn = document.getElementById("btnFilterGapOnly");
  if (btn) {
    if (filterGraphGapOnly) {
      btn.className = "px-2 py-1 bg-rose-600 text-white rounded-lg text-[10px] font-bold";
      btn.textContent = "Semua";
    } else {
      btn.className = "px-2 py-1 hover:text-white hover:bg-slate-800 rounded-lg text-[10px] font-bold";
      btn.textContent = "Gap Saja";
    }
  }
  if (neo4jGraphDataCache) {
    initNeo4jCanvasGraph(neo4jGraphDataCache, false, false);
  }
}

