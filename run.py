"""
Master Application Launcher and CLI Runner for AskMyData.

Commands:
    python run.py init      - Initialize SQLite database with sample data
    python run.py index     - Rebuild ChromaDB schema vector index
    python run.py backend   - Launch FastAPI backend server (port 8000)
    python run.py frontend  - Launch Streamlit frontend application (port 8501)
    python run.py test      - Run automated pytest suite
    python run.py all       - Initialize DB, build index, and run full stack
"""

import sys
import os
import subprocess
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


def run_init():
    print("\n🚀 [1/2] Initializing SQLite Database with Business Sample Data...")
    from database.init_db import init_database
    res = init_database(force=False)
    print(f"✅ Database initialized: {res['database_path']}")
    for tbl, count in res["tables"].items():
        print(f"   • {tbl}: {count} records")


def run_index():
    print("\n🧠 [2/2] Building ChromaDB Schema Vector Index...")
    from rag.vector_store import SchemaVectorStore
    vs = SchemaVectorStore()
    res = vs.build_or_update_index(force=True)
    print(f"✅ ChromaDB vector index {res['status']}: {res['document_count']} schema documents indexed.")


def run_backend():
    print("\n🌐 Starting FastAPI Backend Server on http://127.0.0.1:8000 ...")
    print("📖 OpenAPI Interactive Docs available at: http://127.0.0.1:8000/docs\n")
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)


def run_frontend():
    print("\n💻 Starting Streamlit Frontend on http://localhost:8501 ...\n")
    cmd = [sys.executable, "-m", "streamlit", "run", str(PROJECT_ROOT / "frontend" / "app.py")]
    subprocess.run(cmd)


def run_tests():
    print("\n🧪 Running Pytest Automated Test Suite...\n")
    cmd = [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]
    subprocess.run(cmd)


def run_all():
    print("=" * 60)
    print("⚡ AskMyData: AI-Powered Text-to-SQL Full Stack Launcher ⚡")
    print("=" * 60)
    
    # 1. Database Init
    run_init()
    
    # 2. Vector Index Build
    run_index()
    
    print("\nStarting Backend and Frontend processes...")
    print("Backend API: http://127.0.0.1:8000")
    print("API Docs:    http://127.0.0.1:8000/docs")
    print("Streamlit:   http://localhost:8501")
    print("-" * 60)

    # Launch Backend as subprocess
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"]
    )
    time.sleep(2)

    try:
        # Launch Frontend in foreground
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(PROJECT_ROOT / "frontend" / "app.py")]
        )
    finally:
        print("\nStopping Backend Server...")
        backend_proc.terminate()
        backend_proc.wait()


def print_help():
    print(__doc__)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_help()
        sys.exit(0)

    cmd = sys.argv[1].lower()
    if cmd == "init":
        run_init()
    elif cmd == "index":
        run_index()
    elif cmd == "backend":
        run_backend()
    elif cmd == "frontend":
        run_frontend()
    elif cmd == "test":
        run_tests()
    elif cmd == "all":
        run_all()
    else:
        print(f"Unknown command: '{cmd}'")
        print_help()
