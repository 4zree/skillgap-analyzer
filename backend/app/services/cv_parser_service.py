import io
import re
from typing import List, Tuple
from pypdf import PdfReader

MAX_CV_FILE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_CV_PAGES = 20


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> Tuple[str, int]:
    """
    Mengekstrak teks dari byte berkas PDF sepenuhnya di dalam memori (zero-retention).
    Tidak pernah menulis berkas CV ke sistem berkas maupun basis data.
    """
    if not pdf_bytes:
        raise ValueError("Berkas PDF kosong.")
    if len(pdf_bytes) > MAX_CV_FILE_BYTES:
        raise ValueError("Ukuran berkas PDF melebihi batas maksimal 5 MB.")
    if not pdf_bytes.lstrip().startswith(b"%PDF"):
        raise ValueError("Format berkas tidak valid. Harap unggah dokumen PDF yang sah.")

    try:
        stream = io.BytesIO(pdf_bytes)
        reader = PdfReader(stream)
        if reader.is_encrypted:
            raise ValueError("Berkas PDF terenkripsi/dilindungi kata sandi dan tidak dapat dibaca.")

        pages_to_read = reader.pages[:MAX_CV_PAGES]
        extracted_chunks: List[str] = []
        for page in pages_to_read:
            page_text = page.extract_text() or ""
            if page_text.strip():
                extracted_chunks.append(page_text)

        full_text = "\n".join(extracted_chunks).strip()
        if not full_text:
            raise ValueError(
                "Tidak ada teks yang dapat diekstrak dari PDF ini (kemungkinan berupa hasil pindaian gambar)."
            )
        return full_text, len(reader.pages)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Gagal membaca berkas PDF: {exc}") from exc


def extract_github_urls(text: str) -> List[str]:
    """Mendeteksi tautan repositori GitHub publik yang tercantum di dalam teks CV."""
    if not text:
        return []
    pattern = r"https?://(?:www\.)?github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    cleaned: List[str] = []
    seen = set()
    for url in matches:
        normalized = url.rstrip(".,;:)")
        if normalized.lower() not in seen:
            seen.add(normalized.lower())
            cleaned.append(normalized)
    return cleaned[:10]
