from fastapi.testclient import TestClient
from backend.app.main import app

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
