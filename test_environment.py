"""
Test script to verify all Python packages are installed correctly
Run this after installing requirements.txt
"""

import sys

def test_imports():
    """Test if all required packages can be imported"""

    print("=" * 60)
    print("TESTING PYTHON ENVIRONMENT")
    print("=" * 60)
    print()

    # Check Python version
    print(f"Python Version: {sys.version}")
    print()

    packages = [
        ("pandas", "pd"),
        ("numpy", "np"),
        ("sklearn", "scikit-learn"),
        ("xgboost", "xgb"),
        ("matplotlib.pyplot", "plt"),
        ("seaborn", "sns"),
        ("plotly", "plotly"),
        ("fastapi", "FastAPI"),
        ("uvicorn", "uvicorn"),
        ("pydantic", "pydantic"),
        ("shap", "shap"),
        ("joblib", "joblib"),
    ]

    print("Testing package imports...")
    print("-" * 60)

    failed = []

    for package, alias in packages:
        try:
            if package == "sklearn":
                import sklearn
                version = sklearn.__version__
            elif package == "matplotlib.pyplot":
                import matplotlib.pyplot as plt
                version = plt.matplotlib.__version__
            elif package == "xgboost":
                import xgboost as xgb
                version = xgb.__version__
            else:
                module = __import__(package)
                version = getattr(module, '__version__', 'unknown')

            print(f"✅ {package:30} Version: {version}")
        except ImportError as e:
            print(f"❌ {package:30} FAILED: {str(e)}")
            failed.append(package)

    print("-" * 60)
    print()

    if failed:
        print(f"❌ {len(failed)} package(s) failed to import:")
        for pkg in failed:
            print(f"   - {pkg}")
        print()
        print("Please install missing packages:")
        print(f"   pip install {' '.join(failed)}")
        return False
    else:
        print("=" * 60)
        print("✅ ALL PACKAGES INSTALLED SUCCESSFULLY!")
        print("=" * 60)
        print()
        print("You are ready to proceed with:")
        print("   Task 1.2: Generate Synthetic Data")
        print()
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
