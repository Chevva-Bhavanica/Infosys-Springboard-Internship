
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

from app_database import init_db
from auth import (
    require_auth,
    verify_login_password,
    create_access_token,
    TOKEN_LIFETIME,
)
from routes.bugs import router as bugs_router
from routes.analytics import router as analytics_router
from routes.resolutions import router as resolutions_router

UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
STATIC_DIR = ROOT / "static"

app = FastAPI(
    title="Intelligent Bug Diagnosis Platform",
    description="M1.3 - Bug Submission Module API",
    version="1.0.0",
)

class LoginRequest(BaseModel):
    password: str


@app.post("/api/auth/login")
def login(request: LoginRequest):
    try:
        valid = verify_login_password(request.password)
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured."
        )

    if not valid:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password."
        )

    return {
        "access_token": create_access_token(),
        "token_type": "bearer",
        "expires_in": TOKEN_LIFETIME
    }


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

app.include_router(
    bugs_router,
    prefix="/api",
    dependencies=[Depends(require_auth)]
)

app.include_router(
    analytics_router,
    prefix="/api",
    dependencies=[Depends(require_auth)]
)

app.include_router(
    resolutions_router,
    prefix="/api",
    dependencies=[Depends(require_auth)]
)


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
