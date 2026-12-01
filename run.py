import uvicorn

if __name__ == "__main__":
    print("=" * 65)
    print("Starting SkillGap Analyzer MVP Platform...")
    print("Web Application UI: http://127.0.0.1:8000")
    print("Swagger API Docs:   http://127.0.0.1:8000/docs")
    print("=" * 65)
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
