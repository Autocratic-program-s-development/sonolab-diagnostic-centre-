from fastapi import FastAPI
from app.database import engine
from app import models
from app.auth import router as auth_router
from app.admin import router as admin_router
from app.reports import router as reports_router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sonolab Diagnostic Centre",
    docs_url=None,
    redoc_url=None,
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(admin_router, prefix="/api/admin", tags=["admin"])
app.include_router(reports_router, prefix="/api/reports", tags=["reports"])


@app.get("/api/health")
def health():
    return {"status": "ok"}
