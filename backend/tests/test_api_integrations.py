import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.services.github_service import (
    compute_github_confidence,
    extract_owner_and_repo,
    verify_github_repo,
)

client = TestClient(app)

def test_extract_github_owner_and_repo():
    # Valid URLs
    assert extract_owner_and_repo("https://github.com/fastapi/fastapi") == ("fastapi", "fastapi")
    assert extract_owner_and_repo("https://github.com/tiangolo/fastapi.git") == ("tiangolo", "fastapi")
    assert extract_owner_and_repo("github.com/octocat/Spoon-Knife/") == ("octocat", "Spoon-Knife")
    # Invalid URLs
    assert extract_owner_and_repo("https://gitlab.com/user/repo") is None
    assert extract_owner_and_repo("invalid-string") is None
    assert extract_owner_and_repo("") is None

def test_github_verification_endpoint_invalid_url():
    # Menambahkan skill dengan URL tidak valid
    add_res = client.post("/api/user-skills", json={
        "skill_input": "Python",
        "self_assessed_level": 3,
        "evidence_url": "https://invalid-url.com/something"
    })
    assert add_res.status_code == 201

    # Verifikasi URL tidak valid
    verif_res = client.post("/api/user-skills/SKL-01/verify-github")
    assert verif_res.status_code == 200
    data = verif_res.json()
    assert data["is_valid"] is False
    assert data["confidence_score"] == 0
    assert "tidak valid" in data["message"]

def test_get_live_market_jobs_endpoint():
    res = client.get("/api/job-roles/external/live?query=backend&limit=3")
    assert res.status_code == 200
    jobs = res.json()
    assert isinstance(jobs, list)
    # Jika koneksi internet tersedia, minimal mengembalikan item atau empty list jika timeout
    for j in jobs:
        assert "title" in j
        assert "url" in j

def test_get_devto_articles_endpoint():
    res = client.get("/api/skills/SKL-01/articles?limit=3")
    assert res.status_code == 200
    articles = res.json()
    assert isinstance(articles, list)
    for a in articles:
        assert "title" in a
        assert "url" in a

def test_sync_live_jobs_endpoint():
    res = client.post("/api/job-roles/1/sync-live?query=python&limit=2")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "synced_jobs_count" in data


def test_compute_github_confidence_proportional_and_subfolders():
    # Vue + JS repo with subfolder artifacts (SKL-15 Modern JS / SKL-13 HTML & Templates)
    score, status, artifacts = compute_github_confidence(
        skill_id="SKL-15",
        languages={"Vue": 45000, "JavaScript": 5000, "CSS": 2000},
        file_paths=[
            "README.md",
            "package.json",
            "src/App.vue",
            "src/main.js",
            "vite.config.js",
        ],
        is_fork=False,
        has_docs=True,
        repo_size_kb=250,
    )
    assert score >= 95
    assert status == "Verified"
    assert any("Bahasa cocok: Vue" in a for a in artifacts)
    assert any("package.json" in a or "src/main.js" in a for a in artifacts)

    # Low language ratio without artifacts should score proportionally lower
    low_score, _, low_artifacts = compute_github_confidence(
        skill_id="SKL-15",
        languages={"Python": 90000, "JavaScript": 10000},
        file_paths=["main.py"],
        is_fork=False,
        has_docs=False,
        repo_size_kb=15,
    )
    assert 35 <= low_score < 60
    assert any("Bahasa cocok: JavaScript (10%)" in a for a in low_artifacts)
    assert not any("Bahasa sesuai (Python)" in a for a in low_artifacts)


def test_compute_github_confidence_signatures_and_fork_penalty():
    # SKL-05 Git: .gitignore and .github/workflows in subfolders
    git_score, _, _ = compute_github_confidence(
        skill_id="SKL-05",
        languages={"Python": 12000},
        file_paths=[".gitignore", ".github/workflows/ci.yml", "README.md"],
        is_fork=False,
        has_docs=True,
        repo_size_kb=80,
    )
    assert git_score >= 80

    # SKL-11 ORM & Migrations
    orm_score, _, _ = compute_github_confidence(
        skill_id="SKL-11",
        languages={"Python": 20000},
        file_paths=["backend/alembic/env.py", "backend/app/models.py", "alembic.ini"],
        is_fork=False,
        has_docs=False,
        repo_size_kb=50,
    )
    assert orm_score >= 90

    # SKL-12 Linux & Bash Scripting
    bash_score, _, _ = compute_github_confidence(
        skill_id="SKL-12",
        languages={"Shell": 5000},
        file_paths=["scripts/deploy.sh", "Makefile", "README.md"],
        is_fork=False,
        has_docs=True,
        repo_size_kb=20,
    )
    assert bash_score >= 90

    # Fork penalty -20%
    fork_score, _, fork_artifacts = compute_github_confidence(
        skill_id="SKL-12",
        languages={"Shell": 5000},
        file_paths=["scripts/deploy.sh", "Makefile", "README.md"],
        is_fork=True,
        has_docs=True,
        repo_size_kb=20,
    )
    assert fork_score < bash_score
    assert any("fork (-20%)" in a for a in fork_artifacts)


def test_verify_github_repo_uses_recursive_trees_api():
    repo_resp = MagicMock(
        status_code=200,
        json=lambda: {
            "fork": False,
            "description": "Project PBK Vue",
            "default_branch": "main",
            "size": 180,
            "language": "Vue",
            "stargazers_count": 1,
        },
    )
    lang_resp = MagicMock(
        status_code=200,
        json=lambda: {"Vue": 40000, "JavaScript": 10000},
    )
    tree_resp = MagicMock(
        status_code=200,
        json=lambda: {
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": "package.json", "type": "blob"},
                {"path": "src/App.vue", "type": "blob"},
                {"path": "src/main.js", "type": "blob"},
                {"path": "src/components", "type": "tree"},
                {"path": "src/components/TodoItem.vue", "type": "blob"},
            ]
        },
    )

    mock_client = AsyncMock()
    mock_client.get = AsyncMock(side_effect=[repo_resp, lang_resp, tree_resp])
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("backend.app.services.github_service.httpx.AsyncClient", return_value=mock_client):
        result = asyncio.run(
            verify_github_repo("https://github.com/user/pbk-vue-app", skill_id="SKL-15")
        )

    assert result["status"] == "Verified"
    assert result["confidence_score"] >= 90
    assert result["primary_language"] == "Vue"
    called_urls = [call.args[0] for call in mock_client.get.call_args_list]
    assert any("/git/trees/main?recursive=1" in u for u in called_urls)
