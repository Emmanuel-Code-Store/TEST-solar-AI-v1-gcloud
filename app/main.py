"""
FastAPI Application Entry Point
Solar Panel Classification AI Application
"""

import logging
import os
import sys
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi_socketio import SocketManager
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.database import init_db
from app.services.ai_model import (
    download_model_from_drive,
    load_model_from_path,
    get_model
)
from app.api.v1 import api_router

# ---------------------------------
# LOGGING
# ---------------------------------
logger = setup_logging()
BASE_DIR = Path(__file__).parent.resolve()

# ---------------------------------
# GLOBAL APP STATE
# ---------------------------------
class AppState:
    model_loaded: bool = False
    model_error: Optional[str] = None


app_state = AppState()


# ---------------------------------
# LIFESPAN
# ---------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting...")

    async def background_init():
        loop = asyncio.get_running_loop()

        # --- DB INIT ---
        try:
            await loop.run_in_executor(None, init_db)
            logger.info("Database initialized")
        except Exception as e:
            logger.exception("Database initialization failed")
            app_state.model_error = "Database init failed"

        # --- MODEL INIT ---
        try:
            def prepare_model():
                logger.info("Checking model...")

                if not os.path.exists(settings.MODEL_PATH):
                    logger.warning(f"Model not found at {settings.MODEL_PATH}. Downloading...")
                    try:
                        download_model_from_drive(
                            settings.MODEL_FILE_ID,
                            settings.MODEL_PATH,
                            retries=3
                        )
                        logger.info("Model downloaded successfully")
                    except Exception as dl_error:
                        logger.error(f"Failed to download model: {str(dl_error)}")
                        raise
                else:
                    file_size = os.path.getsize(settings.MODEL_PATH)
                    logger.info(f"Model found at {settings.MODEL_PATH}, size: {file_size} bytes")

                # Verify model file size
                if not os.path.exists(settings.MODEL_PATH):
                    raise RuntimeError(f"Model file does not exist at {settings.MODEL_PATH}")
                    
                if os.path.getsize(settings.MODEL_PATH) < 1_000_000:
                    raise RuntimeError("Model file corrupted or too small (< 1MB)")

                logger.info("Loading model...")
                load_model_from_path(settings.MODEL_PATH)
                logger.info("Model loaded into memory")

            await loop.run_in_executor(None, prepare_model)

            app_state.model_loaded = True
            logger.info("Model loaded successfully")

        except Exception as e:
            logger.exception("Model initialization failed")
            app_state.model_loaded = False
            app_state.model_error = str(e)

    asyncio.create_task(background_init())

    yield

    logger.info("Application shutting down...")


# ---------------------------------
# APP INIT
# ---------------------------------
app = FastAPI(
    title="Solar AI",
    description="AI-powered solar panel classification",
    version="1.0.0",
    lifespan=lifespan
)

# ---------------------------------
# MIDDLEWARE
# ---------------------------------
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=3600,
    same_site="lax",
    https_only=False  # Set True in production
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------
# SOCKET.IO
# ---------------------------------
sio = SocketManager(
    app=app,
    mount_point="/socket.io",
    cors_allowed_origins=settings.CORS_ORIGINS,
    async_mode="asgi"
)

@sio.on("connect")
async def connect(sid, environ):
    logger.info(f"Socket connected: {sid}")
    await sio.emit("message", {"data": "Connected"}, to=sid)

@sio.on("disconnect")
async def disconnect(sid):
    logger.info(f"Socket disconnected: {sid}")


# ---------------------------------
# STATIC FILES
# ---------------------------------
static_dir = BASE_DIR / "static"
templates_dir = BASE_DIR / "templates"

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
else:
    logger.warning("Static directory missing")

# ---------------------------------
# ROUTERS
# ---------------------------------
app.include_router(api_router)

# ---------------------------------
# ROUTES
# ---------------------------------
@app.get("/", response_class=FileResponse)
async def root():
    file_path = static_dir / "index.html"

    if not file_path.exists():
        raise HTTPException(404, "Home page not found")

    return FileResponse(file_path)


@app.get("/analyse", response_class=FileResponse)
async def analyse():
    file_path = templates_dir / "analyse.html"

    if not file_path.exists():
        raise HTTPException(404, "Analyse page not found")

    return FileResponse(file_path)


@app.get("/health")
async def health_check():
    return {
        "status": "ok" if app_state.model_loaded else "starting",
        "model_loaded": app_state.model_loaded,
        "error": app_state.model_error
    }


# ---------------------------------
# LOCAL RUN
# ---------------------------------
if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8080))

    logger.info(f"Running locally on port {port}")
    logger.info(f"Base directory: {BASE_DIR}")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        log_level="info",
        reload=True  # Good for local dev
    )