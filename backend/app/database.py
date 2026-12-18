from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.app.config import settings

# SQLite needs connect_args={"check_same_thread": False}
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

# Konfigurasi PRAGMA SQLite persisten & aman (Minggu 1 Capstone)
if "sqlite" in settings.DATABASE_URL:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def ensure_schema_migrations(target_engine=None):
    """Menambahkan kolom baru secara idempoten pada tabel SQLite yang sudah ada."""
    eng = target_engine or engine
    if "sqlite" not in str(eng.url):
        return

    expected_columns = {
        "user_skills": {
            "tested_level": "INTEGER",
            "last_test_score": "NUMERIC(5, 2)",
            "last_tested_at": "DATETIME",
            "retake_unlocked_at": "DATETIME",
        },
        "analysis_results": {
            "tested_level": "INTEGER",
        },
        "learning_plan_items": {
            "checkpoint_passed": "INTEGER NOT NULL DEFAULT 0",
            "checkpoint_score": "NUMERIC(5, 2)",
            "checkpoint_passed_at": "DATETIME",
            "checkpoint_payload_json": "TEXT",
        },
    }

    with eng.begin() as conn:
        for table_name, columns in expected_columns.items():
            table_exists = conn.execute(
                text("SELECT name FROM sqlite_master WHERE type='table' AND name=:t"),
                {"t": table_name},
            ).fetchone()
            if not table_exists:
                continue

            existing_cols = {
                row[1]
                for row in conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
            }
            for col_name, col_type in columns.items():
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
