from flask import Flask, redirect, url_for
from config import Config
from extensions import db
from flask_migrate import Migrate
from models.article import Article
from models.api_search_history import ApiSearchHistory
from routes.page_routes import page_bp
from routes.api_routes import api_bp

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
migrate = Migrate(app, db)
app.register_blueprint(page_bp)
app.register_blueprint(api_bp)

@app.route("/")
def index():
    return redirect(url_for("page.dashboard"))