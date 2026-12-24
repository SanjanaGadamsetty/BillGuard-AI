"""
Test script to verify FastAPI backend setup
Run this after installing requirements.txt
"""

import sys

def test_backend_imports():
    """Test if all required packages can be imported"""

    print("=" * 60)
    print("TESTING BACKEND ENVIRONMENT")
    print("=" * 60)
    print()

    packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "uvicorn"),
        ("pydantic", "pydantic"),
        ("sklearn", "scikit-learn"),
        ("xgboost", "xgb"),
        ("pandas", "pd"),
        ("numpy", "np"),
    ]

    print("Testing package imports...")
    print("-" * 60)

    failed = []

    for package, alias in packages:
        try:
            if package == "sklearn":
                import sklearn
                version = sklearn.__version__
            elif package == "xgboost":
                import xgboost as xgb
                version = xgb.__version__
            else:
                module = __import__(package)
                version = getattr(module, '__version__', 'unknown')

            print(f"[OK] {package:30} Version: {version}")
        except ImportError as e:
            print(f"[FAIL] {package:30} ERROR: {str(e)}")
            failed.append(package)

    print("-" * 60)
    print()

    if failed:
        print(f"[FAIL] {len(failed)} package(s) failed to import:")
        for pkg in failed:
            print(f"   - {pkg}")
        print()
        print("Please install missing packages:")
        print(f"   pip install {' '.join(failed)}")
        return False
    else:
        print("=" * 60)
        print("[OK] ALL BACKEND PACKAGES INSTALLED SUCCESSFULLY!")
        print("=" * 60)
        print()
        print("You can now start the server:")
        print("   python main.py")
        print()
        print("Or:")
        print("   uvicorn main:app --reload")
        print()
        print("API will be available at:")
        print("   http://localhost:8000")
        print("   http://localhost:8000/docs (Swagger UI)")
        print()
        return True

if __name__ == "__main__":
    success = test_backend_imports()
    sys.exit(0 if success else 1)
