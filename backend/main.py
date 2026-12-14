
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app_database import init_db
from routes.bugs import router as bugs_router
from routes.analytics import router as analytics_router
from routes.resolutions import router as resolutions_router

ROOT = Path(__file__).resolve().parent
UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
STATIC_DIR = ROOT / "static"

app = FastAPI(
    title="Intelligent Bug Diagnosis Platform",
    description="M1.3 - Bug Submission Module API",
    version="1.0.0",
)

default_origins = [
    "http://127.0.0.1:5300",
    "http://localhost:5300",
    "http://127.0.0.1:5174",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
extra_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
allow_origins = ["*"] if "*" in extra_origins else default_origins + extra_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials="*" not in allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(bugs_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(resolutions_router, prefix="/api")

if (STATIC_DIR / "assets").is_dir():
    app.mount(
        "/assets",
        StaticFiles(directory=str(STATIC_DIR / "assets")),
        name="static-assets",
    )


@app.on_event("startup")
def startup():
    init_db()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "module": "M1.3 Bug Submission"
    }


@app.get("/")
def root():
    index_file = STATIC_DIR / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {
        "message": "Bug Diagnosis Platform API",
        "docs": "/docs"
    }


# Custom OpenAPI schema for Swagger file uploads
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Find the bug submission request schema
    for schema in openapi_schema.get(
        "components", {}
    ).get("schemas", {}).values():

        files_schema = schema.get(
            "properties", {}
        ).get("files")

        if files_schema:
            items_schema = files_schema.get("items", {})

            if items_schema.get("type") == "string":
                items_schema.pop("contentMediaType", None)
                items_schema["format"] = "binary"

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
