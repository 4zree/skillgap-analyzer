import os
from typing import List

def _parse_allowed_origins(raw: str) -> List[str]:
    origins = [item.strip() for item in raw.split(",") if item.strip()]
    return origins or ["*"]

class Settings:
    PROJECT_NAME: str = "SkillGap Analyzer API"
    VERSION: str = "1.1.0"
    API_PREFIX: str = "/api"
    
    # Basis data configuration (mendukung SQLite persisten di Docker volume)
    SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", "./skillgap.db")
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{SQLITE_DB_PATH}")
    
    # JWT Authentication configuration (standar Minggu 1 Capstone)
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "skillgap-analyzer-super-secret-jwt-key-2026-production-ready")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_HOURS: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))
    JWT_ISSUER: str = "skillgap-analyzer"
    JWT_AUDIENCE: str = "skillgap-api"
    
    # Mode autentikasi ketat untuk produksi (menolak request tanpa Bearer JWT)
    STRICT_AUTH: bool = os.getenv("STRICT_AUTH", "false").lower() in ("1", "true", "yes")
    
    # CORS configuration (dapat dikonfigurasi via env ALLOWED_ORIGINS, koma-separated)
    ALLOWED_ORIGINS: List[str] = _parse_allowed_origins(
        os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8080,http://127.0.0.1:8080,http://localhost:8000,http://127.0.0.1:8000,null"
        )
    )
    
    DEFAULT_USER_EMAIL: str = "rian@mahasiswa.ac.id"
    DEFAULT_USER_NAME: str = "Rian (Mahasiswa Informatika)"

    # Konfigurasi Asesmen & Guided Quiz
    QUIZAPI_KEY: str = os.getenv("QUIZAPI_KEY", "")
    QUIZ_RETAKE_COOLDOWN_MINUTES: int = int(os.getenv("QUIZ_RETAKE_COOLDOWN_MINUTES", "1440"))

settings = Settings()
