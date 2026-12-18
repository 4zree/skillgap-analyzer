import re
import os
import httpx
from typing import Dict, Any, Optional, List, Tuple

GITHUB_API_BASE = "https://api.github.com"

# Pemetaan artefak penanda kompetensi kanonis (29 Skill: SKL-01 s/d SKL-29)
SKILL_ARTIFACT_SIGNATURES: Dict[str, Dict[str, List[str]]] = {
    # Backend (SKL-01 s/d SKL-12)
    "SKL-01": {"languages": ["python"], "files": ["requirements.txt", "pyproject.toml", "pipfile", "setup.py", ".py"]},
    "SKL-02": {"languages": ["python"], "files": ["main.py", "app.py", "fastapi", "routes", "schemas.py"]},
    "SKL-03": {"languages": ["sql", "python", "plpgsql"], "files": [".sql", "alembic", "models.py", "database.py", "postgres"]},
    "SKL-04": {"languages": ["python", "javascript", "typescript", "go", "java"], "files": ["api", "router", "endpoint", "routes", "openapi"]},
    "SKL-05": {"languages": [], "files": [".gitignore", ".gitattributes", ".github", "readme.md"]},
    "SKL-06": {"languages": ["python", "java", "c++", "typescript", "c#"], "files": ["class", "models", "service", "engine", "interface"]},
    "SKL-07": {"languages": ["python", "javascript", "typescript"], "files": ["auth", "jwt", "security", "token", "login"]},
    "SKL-08": {"languages": ["dockerfile", "shell", "python"], "files": ["dockerfile", "docker-compose.yml", "docker-compose.yaml", ".dockerignore"]},
    "SKL-09": {"languages": ["python", "javascript", "typescript", "go"], "files": ["redis", "cache", "docker-compose"]},
    "SKL-10": {"languages": ["python"], "files": ["test_", "_test.py", "pytest.ini", "tests", "conftest.py"]},
    "SKL-11": {"languages": ["python", "sql"], "files": ["alembic", "migrations", "models.py", "database.py", "alembic.ini"]},
    "SKL-12": {"languages": ["shell", "bash", "dockerfile"], "files": [".sh", "makefile", "dockerfile", ".github/workflows", "deploy"]},

    # Frontend Signatures (SKL-13 s/d SKL-21)
    "SKL-13": {"languages": ["html", "vue", "javascript", "typescript"], "files": ["index.html", ".html", "public/", "app.vue"]},
    "SKL-14": {"languages": ["css", "scss", "vue", "html"], "files": ["style.css", ".css", ".scss", "styles/"]},
    "SKL-15": {"languages": ["javascript", "typescript", "vue"], "files": ["package.json", ".js", "index.js", "app.js", "main.js"]},
    "SKL-16": {"languages": ["javascript", "typescript"], "files": ["react", "package.json", ".jsx", ".tsx", "vite.config"]},
    "SKL-17": {"languages": ["javascript", "typescript", "vue"], "files": ["axios", "fetch", "api", "client", "service"]},
    "SKL-18": {"languages": ["css", "html", "vue"], "files": ["responsive", "media", "viewport", ".css", "index.html"]},
    "SKL-19": {"languages": ["css", "javascript", "typescript", "html"], "files": ["tailwind.config", "postcss.config", "package.json", ".css"]},
    "SKL-20": {"languages": ["javascript", "typescript"], "files": ["jest.config", ".test.js", ".spec.js", ".test.jsx", ".test.tsx"]},
    "SKL-21": {"languages": ["javascript", "typescript", "vue"], "files": ["redux", "store", "zustand", "pinia", "state.js"]},

    # Data Analyst Signatures (SKL-22 s/d SKL-29)
    "SKL-22": {"languages": ["sql", "plpgsql", "tsql"], "files": [".sql", "query", "queries", "schema.sql"]},
    "SKL-23": {"languages": ["python", "jupyter notebook"], "files": ["pandas", "requirements.txt", ".py", ".ipynb", ".csv"]},
    "SKL-24": {"languages": ["python", "jupyter notebook"], "files": ["clean", "preprocess", "impute", ".py", ".ipynb"]},
    "SKL-25": {"languages": ["python", "jupyter notebook", "r"], "files": ["stats", "scipy", "stat", ".py", ".ipynb"]},
    "SKL-26": {"languages": ["python", "jupyter notebook"], "files": ["seaborn", "matplotlib", "plotly", "chart", ".ipynb"]},
    "SKL-27": {"languages": ["python", "jupyter notebook"], "files": ["numpy", "requirements.txt", ".py", ".ipynb"]},
    "SKL-28": {"languages": ["jupyter notebook", "python"], "files": [".ipynb", "jupyter", "notebook", "requirements.txt"]},
    "SKL-29": {"languages": ["python", "sql"], "files": ["etl", "pipeline", "extract", "load", "transform"]},
}


def extract_owner_and_repo(url: str) -> Optional[Tuple[str, str]]:
    """
    Mengekstrak (owner, repo) dari berbagai format tautan GitHub:
    - https://github.com/octocat/Hello-World
    - https://github.com/octocat/Hello-World.git
    - github.com/octocat/Hello-World/
    """
    if not url or not isinstance(url, str):
        return None
    cleaned = url.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    pattern = r"(?:https?:\/\/)?(?:www\.)?github\.com\/([^\/]+)\/([^\/\?\#]+)"
    match = re.search(pattern, cleaned, re.IGNORECASE)
    if match:
        owner = match.group(1).strip()
        repo = match.group(2).strip()
        return owner, repo
    return None


def compute_github_confidence(
    skill_id: Optional[str],
    languages: Dict[str, int],
    file_paths: List[str],
    is_fork: bool = False,
    has_docs: bool = False,
    repo_size_kb: int = 0,
) -> Tuple[int, str, List[str]]:
    """
    Menghitung Confidence Score (0-100%) secara proporsional & deterministik:
    - Base Repo Publik & Dokumentasi (maks +25%): aktif (+20%) + README/deskripsi (+5%)
    - Kesesuaian Bahasa Proporsional (maks +30%): 12% dasar + 18% x rasio bytes bahasa target
    - Kecocokan Artefak File & Subfolder (maks +35%): 1 pola (+20%), 2 pola (+28%), >=3 pola (+35%)
    - Aktivitas & Orisinalitas (maks +10%): bukan fork (+5%) + ukuran substansial >= 10 KB (+5%)
    - Penalti Fork: -20% (minimum 20%)
    """
    lower_paths = [p.lower() for p in file_paths if p]
    has_readme = any(p.endswith("readme.md") or p == "readme" for p in lower_paths)

    confidence = 20
    verified_artifacts: List[str] = []

    if has_docs or has_readme:
        confidence += 5

    signatures = SKILL_ARTIFACT_SIGNATURES.get(skill_id or "", {})
    target_langs = signatures.get("languages", [])
    target_files = signatures.get("files", [])

    # 1. Evaluasi bahasa secara proporsional berdasarkan bytes
    total_bytes = sum(languages.values()) if languages else 0
    matched_lang_names: List[str] = []
    matched_bytes = 0

    for lang_name, byte_count in (languages or {}).items():
        l_low = lang_name.lower()
        if any(tl == l_low or tl in l_low for tl in target_langs):
            matched_lang_names.append(lang_name)
            matched_bytes += int(byte_count or 0)

    if matched_lang_names and total_bytes > 0:
        lang_ratio = min(1.0, matched_bytes / total_bytes)
        lang_points = 12 + round(18 * lang_ratio)
        confidence += lang_points
        lang_pct = round(lang_ratio * 100)
        verified_artifacts.append(f"Bahasa cocok: {', '.join(matched_lang_names[:2])} ({lang_pct}%)")
    elif not target_langs and total_bytes > 0:
        # Untuk skill agnostik-bahasa (seperti SKL-05 Git), beri poin aktivitas kode penuh
        confidence += 30
        verified_artifacts.append("Repositori kode aktif terdeteksi")
    elif not signatures and languages:
        confidence += 25

    # 2. Evaluasi kecocokan pola artefak file di root maupun subfolder
    matched_files: List[str] = []
    matched_pattern_count = 0

    for tf in target_files:
        hit_path = next((p for p in lower_paths if tf in p), None)
        if hit_path:
            matched_pattern_count += 1
            if hit_path not in matched_files:
                matched_files.append(hit_path)

    if matched_pattern_count >= 3:
        confidence += 35
    elif matched_pattern_count == 2:
        confidence += 28
    elif matched_pattern_count == 1:
        confidence += 20

    if matched_files:
        verified_artifacts.extend(matched_files[:3])

    # 3. Bonus orisinalitas & ukuran substansial
    if not is_fork:
        confidence += 5
    if repo_size_kb >= 10:
        confidence += 5

    # 4. Penalti fork
    if is_fork:
        confidence = max(20, confidence - 20)
        verified_artifacts.append("Catatan: Repositori hasil fork (-20%)")

    confidence = max(0, min(100, confidence))
    final_status = "Verified" if confidence >= 60 else "Evidence-Backed"
    return confidence, final_status, verified_artifacts


async def verify_github_repo(
    evidence_url: str,
    skill_id: Optional[str] = None,
    skill_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Melakukan inspeksi terhadap repositori GitHub bukti mahasiswa menggunakan GitHub REST API.
    Memeriksa metadata repo, distribusi bahasa pemrograman, serta struktur file root & subfolder.
    """
    parsed = extract_owner_and_repo(evidence_url)
    if not parsed:
        return {
            "is_valid": False,
            "status": "Self-Reported",
            "confidence_score": 0,
            "message": "Format URL GitHub tidak valid. Contoh yang benar: https://github.com/username/project-repo",
            "verified_artifacts": []
        }

    owner, repo = parsed
    token = os.getenv("GITHUB_TOKEN")
    headers = {
        "User-Agent": "SkillGap-Analyzer-Automated-Verifier/1.0",
        "Accept": "application/vnd.github.v3+json"
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    timeout = httpx.Timeout(6.0, connect=3.0)

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
            # 1. Cek info repositori utama
            repo_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}")
            if repo_res.status_code == 404:
                return {
                    "is_valid": False,
                    "status": "Self-Reported",
                    "confidence_score": 0,
                    "owner": owner,
                    "repo": repo,
                    "message": f"Repositori '{owner}/{repo}' tidak ditemukan di GitHub atau berstatus private.",
                    "verified_artifacts": []
                }
            elif repo_res.status_code == 403:
                return {
                    "is_valid": True,
                    "status": "Evidence-Backed",
                    "confidence_score": 50,
                    "owner": owner,
                    "repo": repo,
                    "message": "Repositori ada, namun audit otomatis terkena GitHub API rate-limit. Status disimpan sebagai Evidence-Backed.",
                    "verified_artifacts": []
                }
            elif repo_res.status_code != 200:
                return {
                    "is_valid": False,
                    "status": "Self-Reported",
                    "confidence_score": 0,
                    "message": f"Gagal mengakses GitHub API (Kode status: {repo_res.status_code}).",
                    "verified_artifacts": []
                }

            repo_data = repo_res.json()
            is_fork = repo_data.get("fork", False)
            stars = repo_data.get("stargazers_count", 0)
            default_branch = repo_data.get("default_branch", "main")
            pushed_at = repo_data.get("pushed_at")
            has_docs = bool((repo_data.get("description") or "").strip())
            repo_size_kb = int(repo_data.get("size") or 0)

            # 2. Cek distribusi bahasa koding
            languages: Dict[str, int] = {}
            lang_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}/languages")
            if lang_res.status_code == 200:
                languages = lang_res.json()

            primary_language = next(iter(languages.keys())) if languages else "Unknown"

            # 3. Cek seluruh struktur file via Git Trees API (fallback ke /contents root)
            file_paths: List[str] = []
            tree_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1")
            if tree_res.status_code == 200:
                tree_items = tree_res.json().get("tree", [])
                file_paths = [
                    item.get("path", "")
                    for item in tree_items[:2000]
                    if isinstance(item, dict) and item.get("path")
                ]

            if not file_paths:
                contents_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents")
                if contents_res.status_code == 200:
                    file_paths = [
                        item.get("name", "")
                        for item in contents_res.json()
                        if isinstance(item, dict) and item.get("name")
                    ]

            # 4. Hitung skor keyakinan proporsional
            confidence, final_status, verified_artifacts = compute_github_confidence(
                skill_id=skill_id,
                languages=languages,
                file_paths=file_paths,
                is_fork=is_fork,
                has_docs=has_docs,
                repo_size_kb=repo_size_kb,
            )

            return {
                "is_valid": True,
                "owner": owner,
                "repo": repo,
                "confidence_score": confidence,
                "status": final_status,
                "primary_language": primary_language,
                "is_fork": is_fork,
                "stars": stars,
                "last_pushed": pushed_at,
                "verified_artifacts": verified_artifacts,
                "message": f"Verifikasi berhasil. Repositori valid dengan tingkat keyakinan {confidence}%."
            }

    except httpx.RequestError as e:
        return {
            "is_valid": False,
            "status": "Evidence-Backed",
            "confidence_score": 40,
            "message": f"Koneksi ke GitHub terhambat ({str(e)}). URL tetap dicatat sebagai bukti mandiri.",
            "verified_artifacts": []
        }
