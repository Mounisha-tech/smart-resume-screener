import os
import sys
import uvicorn

# Ensure the root directory is on Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app.config import settings
from backend.app.database import init_db


def main():
    print("=" * 60)
    print(f"🚀  Starting {settings.PROJECT_NAME} v{settings.PROJECT_VERSION}")
    print("=" * 60)
    
    # Initialize SQLite database
    init_db()
    print("✓ SQLite database initialized successfully")
    print(f"✓ LLM Provider configured: {settings.LLM_PROVIDER.upper()}")
    print("✓ Web Dashboard:  http://localhost:8000")
    print("✓ Swagger Docs:   http://localhost:8000/docs")
    print("✓ Redoc API:      http://localhost:8000/redoc")
    print("=" * 60)
    print("Press CTRL+C to stop the server.\n")

    uvicorn.run(
        "backend.app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()
