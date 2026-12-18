from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_frontend_index_and_modular_js_assets_served():
    """Memastikan index.html dan seluruh modul JS frontend tersaji dengan status 200."""
    res = client.get("/")
    assert res.status_code == 200
    assert "no-cache" in res.headers.get("cache-control", "")
    html = res.text

    expected_scripts = [
        "/static/js/state.js",
        "/static/js/auth.js",
        "/static/js/profile.js",
        "/static/js/catalog.js",
        "/static/js/analysis.js",
        "/static/js/roadmap.js",
        "/static/js/assessment.js",
        "/static/js/neo4j.js",
        "/static/app.js",
    ]
    assert "skillAssessmentModal" in html
    assert "assessHistoryWrap" in html
    assert "moduleLessonModal" in html
    for script_path in expected_scripts:
        assert script_path in html
        js_res = client.get(script_path)
        assert js_res.status_code == 200
        assert "no-cache" in js_res.headers.get("cache-control", "")
        assert len(js_res.text.strip()) > 0
