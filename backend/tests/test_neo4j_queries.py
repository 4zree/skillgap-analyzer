import json
import uuid
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app.models import SkillTestAttempt

client = TestClient(app)

def test_get_neo4j_queries():
    res = client.get("/api/neo4j/queries?role_id=1")
    assert res.status_code == 200
    data = res.json()
    assert data["job_role_id"] == 1
    assert "queries" in data
    assert len(data["queries"]) >= 8

    query_ids = [q["id"] for q in data["queries"]]
    assert "gap_mandatory" in query_ids
    assert "gap_preferred" in query_ids
    assert "matched_verified" in query_ids
    assert "learning_path" in query_ids
    assert "coverage_metrics" in query_ids
    assert "market_centrality" in query_ids
    assert "career_recommendation" in query_ids
    assert "graph_schema" in query_ids

    # Validate Cypher syntax elements and live results preview
    for q in data["queries"]:
        cypher = q["cypher"]
        assert any(k in cypher for k in ["MATCH", "CREATE", "MERGE"])
        assert len(q["explanation"]) > 0
        assert "result_preview" in q
        assert q["result_preview"] is not None
        assert "columns" in q["result_preview"]
        assert len(q["result_preview"]["columns"]) > 0
        assert "rows" in q["result_preview"]

def test_get_neo4j_graph_data():
    res = client.get("/api/neo4j/graph-data?role_id=1")
    assert res.status_code == 200
    data = res.json()
    assert data["role_id"] == 1
    assert "nodes" in data
    assert "edges" in data
    assert data["total_nodes"] > 0
    assert data["total_edges"] > 0

    node_types = {n["type"] for n in data["nodes"]}
    assert "user" in node_types
    assert "role" in node_types
    assert any("skill" in t for t in node_types)

    edge_types = {e["type"] for e in data["edges"]}
    assert "REQUIRES" in edge_types

def test_export_cypher_script():
    res = client.get("/api/neo4j/export-cypher")
    assert res.status_code == 200
    assert "attachment; filename=skillgap_knowledge_graph.cypher" in res.headers.get("Content-Disposition", "")
    content = res.text
    assert "CREATE CONSTRAINT" in content
    assert "MERGE (u:User" in content
    assert "MERGE (s:Skill" in content
    assert "MERGE (jr:JobRole" in content
    assert "REQUIRES" in content
    assert "POSSESSES" in content
    assert "claimed_level" in content
    assert "tested_level" in content


def test_neo4j_syncs_with_tested_level_overclaim():
    """Memastikan Tab 5 Neo4j memakai tested_level efektif sama seperti Tab 3."""
    unique = uuid.uuid4().hex[:8]
    email = f"neo4j_sync_{unique}@mahasiswa.ac.id"
    password = "PasswordNeo4j2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"Neo4j Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    headers = {"Authorization": f"Bearer {tok.json()['access_token']}"}

    try:
        # Klaim FastAPI Level 4 -> awalnya skill_matched di Neo4j
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "FastAPI",
            "self_assessed_level": 4,
        }).status_code == 201

        g1 = client.get("/api/neo4j/graph-data?role_id=1", headers=headers).json()
        f1 = next(n for n in g1["nodes"] if n["id"] == "skill_SKL-02")
        assert f1["type"] == "skill_matched"
        assert f1["level"] == 4

        # Gagal Tes Verifikasi (Level 1) -> harus berubah menjadi skill_gap di Neo4j
        st = client.post("/api/assessments/SKL-02/start", headers=headers, json={"mode": "verification"})
        att_id = st.json()["attempt_id"]
        db = SessionLocal()
        try:
            att = db.query(SkillTestAttempt).filter_by(id=att_id).first()
            wrong = [(int(q["correct_option_index"]) + 1) % 4 for q in json.loads(att.questions_payload_json)]
        finally:
            db.close()
        assert client.post(f"/api/assessments/attempts/{att_id}/submit", headers=headers, json={"answers": wrong}).status_code == 200

        g2 = client.get("/api/neo4j/graph-data?role_id=1", headers=headers).json()
        f2 = next(n for n in g2["nodes"] if n["id"] == "skill_SKL-02")
        assert f2["type"] == "skill_gap"
        assert f2["level"] == 1
    finally:
        client.delete("/api/auth/me", headers=headers)
