import logging

from flask import Flask, redirect, url_for
from config import Config
from extensions import db
from flask_migrate import Migrate
from models.article import Article
from models.api_search_history import ApiSearchHistory
from routes.page_routes import page_bp
from routes.api_routes import api_bp
from utils.error_handlers import register_error_handlers

app = Flask(__name__)
app.config.from_object(Config)

app.logger.setLevel(logging.INFO)

db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(page_bp)
app.register_blueprint(api_bp)

register_error_handlers(app)

app.logger.info("TechStockアプリケーションを起動しました")


@app.route("/")
def index():
    return redirect(url_for("page.dashboard"))