import subprocess
import sys

from pathlib import Path


def test_application_startup():
    project_root = Path(__file__).resolve().parent.parent

    script = """
from config import Config

Config.SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

from app import app
from extensions import db

assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"
assert "page" in app.blueprints
assert "api" in app.blueprints

with app.app_context():
    db.create_all()

    try:
        client = app.test_client()

        response = client.get("/")
        assert response.status_code == 302
        assert response.headers["Location"] == "/dashboard"

        response = client.get("/dashboard")
        assert response.status_code == 200

        response = client.get("/not-found")
        assert response.status_code == 404
        assert "エラー 404" in response.get_data(as_text=True)

        response = client.get("/api/not-found")
        assert response.status_code == 404
        assert response.is_json
        assert response.get_json()["success"] is False

    finally:
        db.session.remove()
        db.drop_all()
"""

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=project_root,
        capture_output=True,
        text=True,
        timeout=30
    )

    assert result.returncode == 0, result.stderr
    assert "TechStockアプリケーションを起動しました" in result.stderr