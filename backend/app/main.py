import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.app.config import settings
from backend.app.database import engine, Base, SessionLocal, ensure_schema_migrations
from backend.app.seed import seed_database
from backend.app.routes import skills, user_skills, job_roles, analysis, learning_plans, auth, neo4j_graph, assessments

# Pastikan tabel database tercipta & migrasi kolom baru aman
Base.metadata.create_all(bind=engine)
ensure_schema_migrations(engine)

# Jalankan seeder data jika database masih kosong
db_session = SessionLocal()
try:
    seed_database(db_session)
finally:
    db_session.close()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API untuk Analisis Kesenjangan Keterampilan Mahasiswa IT"
)

# CORS middleware (hanya aktifkan credentials jika origins spesifik, bukan wildcard)
allow_wildcard_origin = "*" in settings.ALLOWED_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=not allow_wildcard_origin,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def prevent_stale_frontend_cache(request: Request, call_next):
    """Mencegah browser memakai cache JS/HTML lama saat modul frontend diperbarui."""
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return response

# Daftarkan Router API
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(skills.router, prefix=settings.API_PREFIX)
app.include_router(user_skills.router, prefix=settings.API_PREFIX)
app.include_router(job_roles.router, prefix=settings.API_PREFIX)
app.include_router(analysis.router, prefix=settings.API_PREFIX)
app.include_router(learning_plans.router, prefix=settings.API_PREFIX)
app.include_router(neo4j_graph.router, prefix=settings.API_PREFIX)
app.include_router(assessments.router, prefix=settings.API_PREFIX)

@app.get("/health", tags=["System"])
def health_check():
    """Endpoint healthcheck untuk Docker Compose dan pemantauan sistem."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }

# Tentukan path direktori frontend
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))

if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/", include_in_schema=False)
    def serve_frontend_root():
        index_file = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "SkillGap Analyzer API running. Frontend index.html not found."}
else:
    @app.get("/", include_in_schema=False)
    def root_message():
        return {
            "message": "SkillGap Analyzer Backend API",
            "version": settings.VERSION,
            "docs": "/docs"
        }
