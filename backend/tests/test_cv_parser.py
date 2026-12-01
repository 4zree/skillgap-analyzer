import uuid
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def _create_isolated_user():
    unique = uuid.uuid4().hex[:8]
    email = f"cv_test_{unique}@mahasiswa.ac.id"
    password = "PasswordCV2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"CV Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def _build_minimal_pdf_bytes(text: str) -> bytes:
    """Membuat berkas PDF 1.4 valid minimal di memori untuk keperluan unit/integration test."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream_content = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
        ),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(stream_content)} >>\nstream\n".encode("latin-1")
            + stream_content
            + b"\nendstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(pdf)


def test_parse_cv_pdf_zero_retention_and_batch_import():
    """Menguji ekstraksi skill dari PDF in-memory dan penyimpanan batch terisolasi per user."""
    headers = _create_isolated_user()
    try:
        pdf_bytes = _build_minimal_pdf_bytes(
            "Skills: Python, FastAPI, PostgreSQL, Docker, Git. "
            "Repo: https://github.com/student/backend-portfolio"
        )
        res = client.post(
            "/api/user-skills/parse-cv",
            headers=headers,
            files={"file": ("cv_mahasiswa.pdf", pdf_bytes, "application/pdf")},
        )
        assert res.status_code == 200
        data = res.json()

        assert data["filename"] == "cv_mahasiswa.pdf"
        assert data["page_count"] == 1
        assert "tidak disimpan" in data["zero_retention_notice"].lower()
        assert "https://github.com/student/backend-portfolio" in data["detected_github_urls"]

        detected_ids = {s["skill_id"] for s in data["detected_skills"]}
        assert {"SKL-01", "SKL-02", "SKL-03", "SKL-05", "SKL-08"}.issubset(detected_ids)
        assert all(s["already_in_profile"] is False for s in data["detected_skills"])

        # Konfirmasi impor batch
        import_payload = {
            "items": [
                {
                    "skill_id": "SKL-01",
                    "self_assessed_level": 3,
                    "evidence_url": "https://github.com/student/backend-portfolio",
                    "experience_notes": "Impor CV",
                },
                {
                    "skill_id": "SKL-02",
                    "self_assessed_level": 2,
                },
            ]
        }
        imp_res = client.post("/api/user-skills/import-batch", headers=headers, json=import_payload)
        assert imp_res.status_code == 201
        imp_data = imp_res.json()
        assert imp_data["imported_count"] == 2
        assert imp_data["updated_count"] == 0

        # Verifikasi masuk ke profil user dan jika parse ulang terdeteksi already_in_profile=True
        reparse = client.post(
            "/api/user-skills/parse-cv",
            headers=headers,
            files={"file": ("cv_mahasiswa.pdf", pdf_bytes, "application/pdf")},
        )
        assert reparse.status_code == 200
        re_map = {s["skill_id"]: s for s in reparse.json()["detected_skills"]}
        assert re_map["SKL-01"]["already_in_profile"] is True
        assert re_map["SKL-08"]["already_in_profile"] is False
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_parse_cv_rejects_invalid_file_and_corrupt_pdf():
    """Menguji penolakan berkas bukan PDF atau konten PDF tidak valid."""
    headers = _create_isolated_user()
    try:
        res_txt = client.post(
            "/api/user-skills/parse-cv",
            headers=headers,
            files={"file": ("resume.txt", b"Python FastAPI", "text/plain")},
        )
        assert res_txt.status_code == 400

        res_fake_pdf = client.post(
            "/api/user-skills/parse-cv",
            headers=headers,
            files={"file": ("fake.pdf", b"NOT A REAL PDF FILE", "application/pdf")},
        )
        assert res_fake_pdf.status_code == 400
    finally:
        client.delete("/api/auth/me", headers=headers)
