import re
import os
import httpx
from typing import Dict, Any, Optional, List

GITHUB_API_BASE = "https://api.github.com"

# Pemetaan artefak penanda kompetensi kanonis
SKILL_ARTIFACT_SIGNATURES = {
    "SKL-01": {"languages": ["python"], "files": ["requirements.txt", "pyproject.toml", "pipfile", "setup.py", ".py"]},
    "SKL-02": {"languages": ["python"], "files": ["main.py", "app.py", "fastapi"]},
    "SKL-03": {"languages": ["sql", "python"], "files": [".sql", "alembic", "models.py", "database.py"]},
    "SKL-04": {"languages": ["python", "javascript", "typescript", "go"], "files": ["api", "router", "endpoint", "routes"]},
    "SKL-05": {"languages": [], "files": [".gitignore", ".git"]},
    "SKL-06": {"languages": ["python", "java", "c++", "typescript"], "files": ["class", "models", "service"]},
    "SKL-07": {"languages": ["python", "javascript"], "files": ["auth", "jwt", "security", "token", "login"]},
    "SKL-08": {"languages": ["dockerfile"], "files": ["dockerfile", "docker-compose.yml", "docker-compose.yaml", ".dockerignore"]},
    "SKL-09": {"languages": ["python"], "files": ["redis", "cache"]},
    "SKL-10": {"languages": ["python"], "files": ["test_", "_test.py", "pytest.ini", "tests", "conftest.py"]},
    "SKL-11": {"languages": ["python"], "files": ["domain", "repositories", "usecases", "interfaces", "app"]},
    "SKL-12": {"languages": ["yaml"], "files": [".github", "workflows", ".gitlab-ci.yml", "jenkinsfile"]},

    # Frontend Signatures (SKL-13 s/d SKL-21)
    "SKL-13": {"languages": ["html"], "files": ["index.html", ".html"]},
    "SKL-14": {"languages": ["css"], "files": ["style.css", ".css"]},
    "SKL-15": {"languages": ["javascript"], "files": ["package.json", ".js", "index.js", "app.js"]},
    "SKL-16": {"languages": ["javascript", "typescript"], "files": ["react", "package.json", ".jsx", ".tsx"]},
    "SKL-17": {"languages": ["javascript", "typescript"], "files": ["axios", "fetch", "api", "client"]},
    "SKL-18": {"languages": ["css", "html"], "files": ["responsive", "media", "viewport"]},
    "SKL-19": {"languages": ["css", "javascript"], "files": ["tailwind.config.js", "tailwind.config.ts", "postcss.config.js"]},
    "SKL-20": {"languages": ["javascript", "typescript"], "files": ["jest.config.js", ".test.js", ".spec.js", ".test.jsx"]},
    "SKL-21": {"languages": ["javascript", "typescript"], "files": ["redux", "store", "zustand", "reducer", "actions"]},

    # Data Analyst Signatures (SKL-22 s/d SKL-29)
    "SKL-22": {"languages": ["sql"], "files": [".sql", "query", "queries"]},
    "SKL-23": {"languages": ["python"], "files": ["pandas", "requirements.txt", ".py"]},
    "SKL-24": {"languages": ["python"], "files": ["clean", "preprocess", "impute", ".py"]},
    "SKL-25": {"languages": ["python"], "files": ["stats", "scipy", "stat", ".py"]},
    "SKL-26": {"languages": ["python"], "files": ["seaborn", "matplotlib", "tableau", "plotly"]},
    "SKL-27": {"languages": ["python"], "files": ["numpy", "requirements.txt", ".py"]},
    "SKL-28": {"languages": ["jupyter notebook"], "files": [".ipynb", "jupyter"]},
    "SKL-29": {"languages": ["python", "sql"], "files": ["etl", "pipeline", "extract", "load"]}
}

def extract_owner_and_repo(url: str) -> Optional[tuple[str, str]]:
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

async def verify_github_repo(evidence_url: str, skill_id: Optional[str] = None, skill_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Melakukan inspeksi terhadap repositori GitHub bukti mahasiswa menggunakan GitHub REST API.
    Memeriksa:
    1. Keabsahan repositori (apakah public & aktif).
    2. Statistik bahasa pemrograman (language distribution).
    3. Keberadaan file artefak koding pendukung keahlian.
    4. Menghasilkan skor keyakinan verifikasi (Confidence Score 0-100%).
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

            # 2. Cek distribusi bahasa koding
            languages = {}
            lang_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}/languages")
            if lang_res.status_code == 200:
                languages = lang_res.json()

            total_bytes = sum(languages.values()) if languages else 0
            primary_language = next(iter(languages.keys())) if languages else "Unknown"

            # 3. Cek daftar file di root repositori
            contents_res = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents")
            root_files = []
            if contents_res.status_code == 200:
                root_files = [item.get("name", "").lower() for item in contents_res.json() if isinstance(item, dict)]

            # 4. Evaluasi skor keyakinan (Confidence Score)
            confidence = 30 # Base score: Repositori publik valid & aktif
            verified_artifacts = []
            lang_match = False

            # Ambil signature untuk skill target jika tersedia
            signatures = SKILL_ARTIFACT_SIGNATURES.get(skill_id, {})
            target_langs = signatures.get("languages", [])
            target_files = signatures.get("files", [])

            # Cek kecocokan bahasa
            lower_langs = [l.lower() for l in languages.keys()]
            for tl in target_langs:
                if any(tl in l for l in lower_langs):
                    lang_match = True
                    break

            if lang_match:
                confidence += 30
                verified_artifacts.append(f"Bahasa sesuai ({primary_language})")

            # Cek kecocokan artefak file
            matched_files = []
            for rf in root_files:
                for tf in target_files:
                    if tf in rf:
                        matched_files.append(rf)
                        break

            if matched_files:
                confidence += 40
                verified_artifacts.extend(matched_files[:3])
            elif not signatures:
                # Skill umum tanpa signature spesifik
                if languages:
                    confidence += 30

            # Penyesuaian jika fork
            if is_fork:
                confidence = max(20, confidence - 20)
                verified_artifacts.append("Catatan: Repositori hasil fork")

            confidence = min(100, confidence)
            final_status = "Verified" if confidence >= 60 else "Evidence-Backed"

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
