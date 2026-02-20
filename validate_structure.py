#!/usr/bin/env python
"""
Validation script to verify the restructured project is working correctly
"""
import sys
import os

def check_imports():
    """Verify all critical imports work"""
    print("\n🔍 Checking imports...")
    try:
        from app.core.config import settings
        print("  ✅ app.core.config")
        
        from app.database import init_db, User, HistoricalAnalysis
        print("  ✅ app.database")
        
        from app.services.ai_model import classify_image, load_model_from_path
        print("  ✅ app.services.ai_model")
        
        from app.services import get_current_user_from_cookie
        print("  ✅ app.services (auth)")
        
        from app.schemas import UserCreate, ClassificationResponse
        print("  ✅ app.schemas")
        
        from app.api.v1 import api_router
        print("  ✅ app.api.v1")
        
        from app.api.v1.endpoints import auth, analysis, user
        print("  ✅ app.api.v1.endpoints")
        
        return True
    except ImportError as e:
        print(f"  ❌ Import failed: {e}")
        return False

def check_structure():
    """Verify directory structure"""
    print("\n📁 Checking directory structure...")
    directories = [
        "app",
        "app/api",
        "app/api/v1",
        "app/api/v1/endpoints",
        "app/core",
        "app/schemas",
        "app/services",
        "tests",
        "ml_artifacts",
        "data",
        "static",
    ]
    
    all_exist = True
    for dir_path in directories:
        if os.path.isdir(dir_path):
            print(f"  ✅ {dir_path}/")
        else:
            print(f"  ❌ {dir_path}/ NOT FOUND")
            all_exist = False
    
    return all_exist

def check_files():
    """Verify key files exist"""
    print("\n📄 Checking key files...")
    files = [
        "main.py",
        "app/__init__.py",
        "app/database.py",
        "app/core/config.py",
        "app/core/logging.py",
        "app/schemas/__init__.py",
        "app/services/__init__.py",
        "app/services/ai_model.py",
        "app/services/email.py",
        "app/api/__init__.py",
        "app/api/v1/__init__.py",
        "app/api/v1/endpoints/__init__.py",
        "app/api/v1/endpoints/auth.py",
        "app/api/v1/endpoints/analysis.py",
        "app/api/v1/endpoints/user.py",
        "tests/__init__.py",
        "tests/conftest.py",
        "tests/test_api.py",
        "tests/test_model.py",
        "README_NEW.md",
        "MIGRATION_GUIDE.md",
    ]
    
    all_exist = True
    for file_path in files:
        if os.path.isfile(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} NOT FOUND")
            all_exist = False
    
    return all_exist

def check_model_path():
    """Verify model path configuration"""
    print("\n🤖 Checking model configuration...")
    try:
        from app.core.config import settings
        model_path = settings.MODEL_PATH
        print(f"  Model path: {model_path}")
        
        if os.path.exists(model_path):
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            print(f"  ✅ Model file exists ({size_mb:.1f} MB)")
        else:
            print(f"  ℹ️  Model will be downloaded on startup")
        
        return True
    except Exception as e:
        print(f"  ❌ Model check failed: {e}")
        return False

def main():
    """Run all validation checks"""
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║            PROJECT STRUCTURE VALIDATION SCRIPT                    ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    
    results = {
        "Imports": check_imports(),
        "Structure": check_structure(),
        "Files": check_files(),
        "Model Configuration": check_model_path(),
    }
    
    print("\n" + "=" * 70)
    print("VALIDATION RESULTS:")
    print("=" * 70)
    
    all_passed = True
    for check, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {check}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 70)
    
    if all_passed:
        print("\n🎉 All validation checks passed!")
        print("\nYour project is ready to use. Start it with:")
        print("  python main.py")
        return 0
    else:
        print("\n⚠️  Some validation checks failed.")
        print("Please review the output above and correct any issues.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
