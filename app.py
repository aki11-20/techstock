from flask import Flask
from config import Config
from extensions import db
from flask_migrate import Migrate
from models.article import Article
from models.api_search_history import ApiSearchHistory

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
migrate = Migrate(app, db)

@app.route("/")
def index():
    return "Hello World"