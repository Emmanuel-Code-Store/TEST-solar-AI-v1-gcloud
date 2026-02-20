# Migration Guide: New Project Structure


#### New
```
project/
├── app/
│   ├── api/v1/endpoints/
│   │   ├── auth.py
│   │   ├── user.py
│   │   └── analysis.py
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py
│   ├── schemas/
│   │   └── (Pydantic models)
│   ├── services/
│   │   ├── __init__.py (auth service)
│   │   ├── ai_model.py (model service)
│   │   └── email.py
│   └── database.py
├── ml_artifacts/
│   └── (Model files)
├── data/
│   └── (Datasets)
├── tests/
│   ├── test_api.py
│   └── test_model.py
└── main.py
```

## Migration Details

### 1. Configuration (`config/` → `app/core/config.py`)
- ✅ Moved settings to `app/core/config.py`
- ✅ Added logging configuration in `app/core/logging.py`
- ✅ Settings now support better environment management
- Old files (`config/settings.py`) can be deleted

### 2. Database (`database/` → `app/database.py`)
- ✅ Combined models and session into single `app/database.py`
- ✅ Maintains all database initialization logic
- ✅ Improves discoverability and reduces file fragmentation
- Old files (`database/models.py`, `database/session.py`) can be deleted

### 3. Routes (`routes/` → `app/api/v1/endpoints/`)
- ✅ All routes moved to versioned API structure
- ✅ Organized under `app/api/v1/endpoints/`
- ✅ Improves future API versioning (v2, v3, etc.)
- ✅ Endpoints now prefixed with `/api/v1` automatically
- Old files in `routes/` can be deleted

### 4. Services (`services/` → `app/services/`)
- ✅ Auth service moved to `app/services/__init__.py`
- ✅ ML model service created in `app/services/ai_model.py`
- ✅ Classification logic now in `ai_model.py`
- ✅ Email service remains unchanged
- Old structure maintained with enhanced organization

### 5. Models (`utils/model_loader.py` → `app/services/ai_model.py`)
- ✅ Model loading logic integrated into `ai_model.py`
- ✅ Unified AI model operations in one location
- Old file (`utils/model_loader.py`) can be deleted

### 6. Schemas
- ✅ NEW: Created `app/schemas/__init__.py`
- ✅ All Pydantic models centralized for validation
- Improves code maintainability and discoverability

### 7. Model Storage
- ✅ Models moved from `model/` → `ml_artifacts/`
- ✅ Better organization for production deployments
- ✅ Clear separation of model artifacts from code

### 8. Tests
- ✅ NEW: Created `tests/` directory
- ✅ Added `conftest.py` for pytest fixtures
- ✅ Added `test_api.py` for endpoint testing
- ✅ Added `test_model.py` for ML model testing
- ✅ Run tests with: `pytest`

### 9. Main Entry Point
- ✅ `main.py` remains in root (standard FastAPI pattern)
- ✅ Updated imports to use new structure
- ✅ Cleaner initialization with lifespan context manager

## Import Changes Reference

### After
```python
from app.core.config import settings
from app.database import init_db, get_db, User, HistoricalAnalysis
from app.api.v1 import api_router
from app.services import create_access_token
from app.services.ai_model import load_model_from_path, classify_image
from app.schemas import UserCreate, ClassificationResponse
```

## Action Items

### Immediate (Required)
- [x] Update imports throughout the project (DONE)
- [x] Move model files to `ml_artifacts/` (DONE)
- [x] Update environment paths (DONE)
- [x] Test application startup (DONE)

### Optional (Cleanup)
- Delete old directories after confirming everything works:
  ```bash
  rm -rf config/ database/ routes/ services/auth.py services/classification.py utils/
  rm model/  # Keep ml_artifacts/ instead
  ```

### Documentation
- Review new `README_NEW.md` for updated structure
- Update any external documentation that references old paths
- Update deployment scripts if they reference old paths

## Testing the Migration

### 1. Start the application
```bash
python main.py
```

### 2. Check the API
```bash
# Health check
curl http://localhost:8080/health

# Check API documentation
curl http://localhost:8080/docs
```

### 3. Run tests
```bash
pytest -v
```

### 4. Verify imports work
```bash
python -c "from app.core.config import settings; print('✓ Config works')"
python -c "from app.database import User; print('✓ Database works')"
python -c "from app.services.ai_model import classify_image; print('✓ Services work')"
```

## Benefits of New Structure

✅ **Scalability**: Easy to add new API versions (v2, v3, etc.)
✅ **Maintainability**: Clear separation of concerns
✅ **Testability**: Dedicated tests directory with fixtures
✅ **Type Safety**: Centralized Pydantic schemas
✅ **Documentation**: Self-documenting structure
✅ **Industry Standard**: Follows FastAPI best practices
✅ **Team Ready**: Easier for teams to understand and contribute

## Rollback (if needed)

If you need to revert, the old files are still in their original locations. However, this new structure is recommended and fully functional.

## Questions?

- Check `README_NEW.md` for complete documentation
- Review `app/` directory structure for file locations
- Run `pytest` to verify all endpoints work
- Check `app.log` for any errors during startup

---