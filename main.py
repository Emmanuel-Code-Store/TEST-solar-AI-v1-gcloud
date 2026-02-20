"""FastAPI Application Entry Point

Solar Panel Classification AI Application
Serves ML model endpoints and web interface for solar panel condition classification.
"""
import logging
import os
import sys
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi_socketio import SocketManager
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.database import init_db
from app.services.ai_model import download_model_from_drive, load_model_from_path
from app.api.v1 import api_router

# ---- LOGGING ----
logger = setup_logging()
logger.debug(f"Python path: {sys.path}")

# ---- LIFESPAN ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events.

    Initialization of heavy resources (database, model download/load)
    is done in a background task so the server process can bind to the
    configured port immediately. This prevents Cloud Run timing out
    while waiting for the container to start listening.
    """
    logger.info("Starting application (background init)...")

    async def _background_init():
        try:
            loop = asyncio.get_running_loop()

            # Initialize DB in a thread to avoid blocking the event loop
            try:
                await loop.run_in_executor(None, init_db)
                logger.info("Database initialized (background)")
            except Exception as e:
                logger.error(f"Database initialization failed: {str(e)}", exc_info=True)

            # Model setup and loading (performed in executor)
            def _prepare_and_load_model():
                try:
                    logger.debug(f"Checking model at {settings.MODEL_PATH}")

                    if not os.path.exists(settings.MODEL_PATH):
                        logger.info("Model not found. Downloading...")
                        download_model_from_drive(settings.MODEL_FILE_ID, settings.MODEL_PATH, retries=3)

                    elif os.path.getsize(settings.MODEL_PATH) < 1_000_000:
                        logger.warning("Model too small. Redownloading...")
                        os.remove(settings.MODEL_PATH)
                        download_model_from_drive(settings.MODEL_FILE_ID, settings.MODEL_PATH, retries=3)

                    else:
                        logger.info(f"Model exists. Size: {os.path.getsize(settings.MODEL_PATH)} bytes")

                    logger.info("Loading model...")
                    load_model_from_path(settings.MODEL_PATH)
                    logger.info("Model loaded successfully (background)")

                except Exception as e:
                    logger.error(f"Model initialization failed: {str(e)}", exc_info=True)

            await loop.run_in_executor(None, _prepare_and_load_model)

        except Exception as e:
            logger.error(f"Background initialization failed: {str(e)}", exc_info=True)

    # start background initialization but don't await it here
    asyncio.create_task(_background_init())

    yield

    logger.info("Shutting down...")

# ---- APP INIT ----
app = FastAPI(
    title="Solar AI",
    description="AI-powered solar panel classification and analysis",
    version="1.0.0",
    lifespan=lifespan
)

# ---- SESSION MIDDLEWARE ----
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=3600,
    same_site="lax",
    https_only=False  # Change to True in production
)

# ---- CORS MIDDLEWARE ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- SOCKET.IO ----
sio = SocketManager(
    app=app,
    mount_point="/socket.io",
    cors_allowed_origins=settings.CORS_ORIGINS,
    async_mode="asgi"
)

@sio.on("connect")
async def connect(sid, environ):
    logger.info(f"Socket.IO client connected: {sid}")
    await sio.emit("message", {"data": "Connected to Solar AI server"}, to=sid)

@sio.on("disconnect")
async def disconnect(sid):
    logger.info(f"Socket.IO client disconnected: {sid}")

# ---- STATIC FILES ----
app.mount("/static", StaticFiles(directory="static"), name="static")

logger.info(f"Current working directory: {os.getcwd()}")
try:
    logger.info(f"Static directory contents: {os.listdir('static')}")
except FileNotFoundError:
    logger.error("Static directory not found")

# ---- API ROUTES ----
app.include_router(api_router)

# ---- STATIC ROUTES ----
@app.get("/", response_class=FileResponse)
async def root():
    """Serve home/login page"""
    file_path = Path(__file__).parent / "static" / "index.html"
    logger.debug(f"Serving file: {file_path}")
    
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail="Home page not found")
    
    return FileResponse(file_path)

@app.get("/analyse", response_class=FileResponse)
async def analyse():
    """Serve analysis/classification page"""
    file_path = Path(__file__).parent / "templates" / "analyse.html"
    logger.debug(f"Serving file: {file_path}")
    
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail="Analysis page not found")
    
    return FileResponse(file_path)

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """Serve favicon"""
    favicon_path = os.path.join("static", "favicon.ico")
    return FileResponse(favicon_path)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    from app.services.ai_model import get_model
    
    try:
        model = get_model()
        return {"status": "ok", "model_loaded": True}
    except HTTPException as e:
        logger.error(f"Health check failed: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "model_loaded": False,
            "detail": str(e)
        }

# ---- LOCAL RUN ----
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"Starting server on port {port}")
    logger.info(f"Static directory: {os.path.abspath('static')}")
    logger.info(f"Templates directory: {os.path.abspath('templates')}")
    
    # Verify required directories exist
    if not os.path.exists('static'):
        logger.error("ERROR: static directory not found!")
    if not os.path.exists('templates'):
        logger.error("ERROR: templates directory not found!")
    
    try:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=port,
            log_level="info"
        )
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}", exc_info=True)
        sys.exit(1)

