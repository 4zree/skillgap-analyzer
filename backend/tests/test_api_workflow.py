from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_get_skills():
    res = client.get("/api/skills")
    assert res.status_code == 200
    skills = res.json()
    assert len(skills) >= 12  # 29 skills across 3 roles
    ids = {s["id"] for s in skills}
    assert "SKL-01" in ids
    assert "SKL-02" in ids

def test_normalize_endpoint():
    res = client.post("/api/skills/normalize", json={"query": "postgres"})
    assert res.status_code == 200
    data = res.json()
    assert data["matched"] is True
    assert data["canonical_skill_id"] == "SKL-03"
    assert data["canonical_name"] == "PostgreSQL"

    # Test slash handling
    res_slash = client.post("/api/skills/normalize", json={"query": "REST/API"})
    assert res_slash.status_code == 200
    assert res_slash.json()["matched"] is True
    assert res_slash.json()["canonical_skill_id"] == "SKL-04"

def test_get_job_roles():
    res = client.get("/api/job-roles")
    assert res.status_code == 200
    roles = res.json()
    assert len(roles) >= 1
    jr = roles[0]
    assert jr["title"] == "Junior Backend Developer"
    assert len(jr["requirements"]) == 12

def test_user_skills_and_analysis_workflow():
    # 1. Check user skills
    res_us = client.get("/api/user-skills")
    assert res_us.status_code == 200
    initial_count = len(res_us.json())

    # 2. Add skill using alias 'fast api'
    res_add = client.post("/api/user-skills", json={
        "skill_input": "fast api",
        "self_assessed_level": 3,
        "evidence_url": "https://github.com/rian/fastapi-demo",
        "experience_notes": "Membuat API CRUD dengan FastAPI dan Pydantic"
    })
    assert res_add.status_code == 201
    added = res_add.json()
    assert added["skill_id"] == "SKL-02"
    assert added["canonical_name"] == "FastAPI"

    # 3. Run Analysis
    res_analysis = client.post("/api/analysis/run", json={
        "job_role_id": 1,
        "method_name": "Rule-Based Baseline"
    })
    assert res_analysis.status_code == 201
    analysis_data = res_analysis.json()
    assert analysis_data["simple_coverage_score"] > 0
    assert analysis_data["weighted_coverage_score"] > 0
    assert len(analysis_data["details"]) == 12

    # Check FastAPI is matched now
    fastapi_detail = next(d for d in analysis_data["details"] if d["skill_id"] == "SKL-02")
    assert fastapi_detail["result_status"] == "Matched"
    assert fastapi_detail["priority_level"] == "None"

def test_learning_plan_workflow():
    # 1. Get plan
    res_plan = client.get("/api/learning-plans?job_role_id=1")
    assert res_plan.status_code == 200
    plan = res_plan.json()
    assert "id" in plan

    # 2. Add Redis (SKL-09) to plan
    res_item = client.post("/api/learning-plans/items?job_role_id=1", json={
        "skill_id": "SKL-09",
        "target_week": 2,
        "completion_notes": "Pelajari redis caching untuk optimasi query"
    })
    assert res_item.status_code in [201, 400] # 400 if already added in previous run

    # 3. Check plan items
    res_plan_after = client.get("/api/learning-plans?job_role_id=1")
    assert res_plan_after.status_code == 200
    items = res_plan_after.json()["items"]
    redis_item = next((i for i in items if i["skill_id"] == "SKL-09"), None)
    if redis_item:
        # Update status to 'In Progress'
        res_update = client.put(f"/api/learning-plans/items/{redis_item['id']}", json={
            "status": "In Progress"
        })
        assert res_update.status_code == 200
        assert res_update.json()["status"] == "In Progress"
