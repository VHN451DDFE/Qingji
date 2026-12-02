import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from api.index import app


BACKEND_ROOT = Path(__file__).resolve().parents[1]


def test_vercel_entry_exposes_health_endpoint():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "ok"


def test_vercel_requires_mysql_and_strong_jwt_secret():
    environment = os.environ.copy()
    environment.pop("DATABASE_URL", None)
    environment.pop("JWT_SECRET", None)
    environment["VERCEL"] = "1"

    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=BACKEND_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "Vercel requires DATABASE_URL" in result.stderr


def test_vercel_uses_non_persistent_database_connections():
    environment = os.environ.copy()
    environment["VERCEL"] = "1"
    environment["DATABASE_URL"] = "mysql+pymysql://user:password@localhost/qingji"
    environment["JWT_SECRET"] = "x" * 32

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from sqlalchemy.pool import NullPool; from app.db.session import engine; "
            "assert isinstance(engine.pool, NullPool)",
        ],
        cwd=BACKEND_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
