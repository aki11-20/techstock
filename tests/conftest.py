import pytest

from flask import Flask
from extensions import db
from models.article import Article
from models.api_search_history import ApiSearchHistory
from routes.api_routes import api_bp
from routes.page_routes import page_bp
from pathlib import Path
from utils.error_handlers import register_error_handlers

@pytest.fixture
def app():
    project_root = Path(__file__).resolve().parent.parent

    test_app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static")
    )

    test_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    db.init_app(test_app)

    test_app.register_blueprint(api_bp)
    test_app.register_blueprint(page_bp)

    register_error_handlers(test_app)

    with test_app.app_context():
        db.create_all()

        try:
            yield test_app
        finally:
            db.session.remove()
            db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()