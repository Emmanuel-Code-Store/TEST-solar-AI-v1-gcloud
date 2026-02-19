import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse
from fastapi_socketio import SocketManager
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
import os
import sys
from config.settings import settings
from database.session import init_db
from utils.model_loader import download_model_from_drive, load_model_from_path
from routes import auth, user, analysis

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
logger.debug(f"Python path: {sys.path}")

# Lifespan handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    init_db()
    logger.info("Database initialized")
    model_path = "model/DEV-solar_panel_model-v2.h5"
    model_file_id = settings.MODEL_FILE_ID
    try:
        logger.debug(f"Checking model at {model_path}")
        if not os.path.exists(model_path):
            logger.info(f"Model not found at {model_path}. Downloading from Google Drive...")
            download_model_from_drive(model_file_id, model_path, retries=3)
        elif os.path.getsize(model_path) < 1_000_000:
            logger.warning(f"Model at {model_path} is too small ({os.path.getsize(model_path)} bytes). Redownloading...")
            os.remove(model_path)
            download_model_from_drive(model_file_id, model_path, retries=3)
        else:
            logger.info(f"Model exists at {model_path}, size: {os.path.getsize(model_path)} bytes")

        logger.info("Loading model...")
        load_model_from_path(model_path)  # Loads into global _model in utils/model_loader
        logger.info("Model loaded successfully")
    except Exception as e:
        logger.error(f"Failed to initialize model: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Startup failed: {str(e)}")
    yield
    logger.info("Shutting down...")

# Initialize FastAPI app
app = FastAPI(lifespan=lifespan)

# Add SessionMiddleware
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=3600,
    same_site="lax",
    https_only=False  # Set to True in production
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Initialize templates
templates = Jinja2Templates(directory="templates")

# Log working directory and static contents
logger.info(f"Current working directory: {os.getcwd()}")
try:
    logger.info(f"Static directory contents: {os.listdir('static')}")
except FileNotFoundError:
    logger.error("Static directory not found")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Socket.IO
sio = SocketManager(
    app=app,
    mount_point="/socket.io",
    cors_allowed_origins=settings.CORS_ORIGINS,
    async_mode="asgi"
)

# Socket.IO event handlers
@sio.on("connect")
async def connect(sid, environ):
    logger.info(f"Socket.IO client connected: {sid}")
    await sio.emit("message", {"data": "Connected to Solar AI server"}, to=sid)

@sio.on("disconnect")
async def disconnect(sid):
    logger.info(f"Socket.IO client disconnected: {sid}")

# Root endpoint
@app.get("/", response_class=FileResponse)
async def root():
    file_path = Path(__file__).parent / "static" / "index.html"
    logger.debug(f"Attempting to serve file: {file_path}")
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail="Home page not found")
    logger.info(f"Serving file: {file_path}")
    return FileResponse(file_path)

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    favicon_path = os.path.join("static", "favicon.ico")
    return FileResponse(favicon_path)
    
# Health check endpoint
@app.get("/health")
async def health_check():
    from utils.model_loader import get_model
    try:
        model = get_model()
        return {"status": "ok", "model_loaded": True}
    except HTTPException as e:
        logger.error(f"Health check failed: {str(e)}", exc_info=True)
        return {"status": "error", "model_loaded": False, "detail": str(e)}

# Include routers
try:
    logger.debug("Including auth router")
    app.include_router(auth.router)
    logger.debug("Including user router")
    app.include_router(user.router)
    logger.debug("Including analysis router")
    app.include_router(analysis.router)
except ImportError as e:
    logger.error(f"Failed to include router: {str(e)}", exc_info=True)
    raise

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)