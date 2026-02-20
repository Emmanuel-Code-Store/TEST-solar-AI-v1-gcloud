# Solar Panel Classification AI 🌞

AI-powered solar panel fault detection and classification using FastAPI and deep learning.

## Project Structure

```
my-ai-project/
├── app/                         # Main application package
│   ├── __init__.py
│   ├── main.py                  # Entry point (now in root)
│   ├── database.py              # Database configuration & models
│   ├── api/                     # API-specific logic
│   │   ├── __init__.py
│   │   ├── deps.py              # Dependencies (e.g., getting model instances)
│   │   └── v1/                  # Versioning your API
│   │       ├── __init__.py
│   │       └── endpoints/       # Individual route files
│   │           ├── __init__.py
│   │           ├── auth.py      # Authentication endpoints
│   │           ├── analysis.py  # Classification endpoints
│   │           └── user.py      # User profile endpoints
│   ├── core/                    # Global config (settings, security, logging)
│   │   ├── __init__.py
│   │   ├── config.py            # Settings configuration
│   │   └── logging.py           # Logging setup
│   ├── schemas/                 # Pydantic schemas (Request/Response shapes)
│   │   └── __init__.py
│   └── services/                # THE AI BRAIN: Business logic & ML wrappers
│       ├── __init__.py          # Authentication service
│       ├── ai_model.py          # ML model loader and inference
│       └── email.py             # Email service
├── static/                      # Frontend HTML/CSS/JS
│   ├── index.html
│   ├── signup.html
│   ├── analyse.html
│   ├── css/
│   ├── js/
│   └── images/
├── templates/                   # Optional Jinja2 templates
├── tests/                       # Test suite
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures (e.g., a test client)
│   ├── test_api.py              # Tests for your endpoints
│   └── test_model.py            # Unit tests for the AI model logic
├── ml_artifacts/                # Saved .h5, .pkl, or .onnx model files
│   └── .gitkeep
├── data/                        # Local datasets (not tracked in Git)
│   └── .gitkeep
├── main.py                      # Root entry point for FastAPI app
├── start.sh                     # Startup script
├── requirements.txt             # Dependencies
├── Dockerfile                   # Production container setup
├── .env                         # Environment variables (secrets, paths)
├── .gitignore                   # Git ignore file
└── README.md                    # This file
```

## Architecture Overview

### Core Layers

1. **API Layer** (`app/api/`)
   - Versioned API endpoints (v1)
   - Route organization by domain (auth, analysis, user)
   - Request/response validation with Pydantic schemas

2. **Services Layer** (`app/services/`)
   - **ai_model.py**: ML model loading, inference, classification logic
   - **__init__.py**: Authentication JWT creation and verification
   - **email.py**: Email notification service
   - This is where business logic lives

3. **Data Layer** (`app/database.py`)
   - SQLAlchemy ORM models
   - Database session management
   - Migration-ready structure

4. **Configuration** (`app/core/`)
   - Environment-based settings
   - Logging configuration
   - Security settings (JWT, CORS)

5. **Schemas** (`app/schemas/`)
   - Pydantic models for request/response validation
   - Type safety and documentation

## Installation

### Prerequisites
- Python 3.11+
- pip
- Virtual environment (recommended)

### Setup

```bash
# Clone the repository
git clone <repo-url>
cd PROJ-test-solar-AI-local-v1-fast_api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration
```

## Running the Application

### Development

```bash
# Using the start script
chmod +x start.sh
./start.sh

# Or directly with Python
python main.py

# Or with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

### Production (Docker)

```bash
# Build image
docker build -t solar-ai .

# Run container
docker run -p 8080:8080 --env-file .env solar-ai
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/token` - Login with username/password
- `POST /api/v1/auth/users` - Register new user
- `GET /api/v1/auth/login` - Serve login page
- `GET /api/v1/auth/signup` - Serve signup page
- `GET /api/v1/auth/logout` - Logout user
- `GET /api/v1/auth/login/google` - Google OAuth
- `GET /api/v1/auth/login/github` - GitHub OAuth

### Classification
- `POST /api/v1/analysis/classify` - Classify solar panel image

### User
- `GET /api/v1/user/analyse-history` - Get user's analysis history

### Health
- `GET /health` - Health check

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_api.py
```

## Environment Variables

Create a `.env` file in the root directory:

```
DATABASE_URL=sqlite:///./database.db
SECRET_KEY=your-secret-key-here
MODEL_FILE_ID=google-drive-file-id
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:8000"]
```

## Model Management

The AI model is automatically downloaded from Google Drive on startup if not present locally.

### Model Configuration
- Path: `ml_artifacts/DEV-solar_panel_model-v2.h5`
- Format: Keras H5
- Input size: 224x224 RGB images
- Classes: Bird-drop, Clean, Dusty, Electrical-Damage, Physical-Damage, Snow-Covered, Dirty

### Model Operations
- Download: Handled in `app/services/ai_model.py`
- Caching: Model cached in memory after first load
- Inference: Images preprocessed and classified

## Technologies Used

- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation and serialization
- **TensorFlow/Keras**: Deep learning model
- **Authlib**: OAuth integration
- **FastAPI-SocketIO**: Real-time WebSocket support

## Project Highlights

✨ **Clean Architecture**: Separation of concerns with organized layers
🔐 **Authentication**: JWT tokens + OAuth (Google, GitHub)
🤖 **ML Integration**: Seamless model loading and inference
📊 **Database**: SQLAlchemy ORM with async session support
✅ **Testing**: Comprehensive unit and integration tests
🐳 **Containerization**: Docker-ready with production config
📝 **Documentation**: Well-documented code and API

## Development Workflow

1. Create feature branch
2. Make changes following the project structure
3. Write tests in `tests/`
4. Ensure all tests pass: `pytest`
5. Commit and create pull request

## Troubleshooting

### Model Download Issues
- Check `MODEL_FILE_ID` in `.env`
- Ensure Google Drive file is shared publicly
- Check internet connection

### Database Errors
- Verify `DATABASE_URL` in `.env`
- For SQLite: ensure `database.db` has write permissions
- Check for migration issues with SQLAlchemy

### CORS Issues
- Update `CORS_ORIGINS` in `app/core/config.py`
- Check that frontend URL matches allowed origins

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Create an issue on GitHub
- Contact: support@solarpanel-ai.com

---

**Happy Analyzing! 🚀**
