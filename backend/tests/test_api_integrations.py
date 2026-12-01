import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.services.github_service import extract_owner_and_repo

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
