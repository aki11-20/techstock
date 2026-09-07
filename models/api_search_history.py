from extensions import db
from datetime import datetime, timezone

class ApiSearchHistory(db.Model):
    __tablename__ = "api_search_histories"

    id = db.Column(db.Integer, primary_key=True)
    query = db.Column(db.String(100), nullable=False)
    top_days = db.Column(db.Integer, nullable=True)
    page = db.Column(db.Integer, nullable=False)
    per_page = db.Column(db.Integer, nullable=False)
    result_count = db.Column(db.Integer, nullable=False)
    http_status = db.Column(db.Integer, nullable=True)
    success = db.Column(db.Boolean, nullable=False)
    error_message = db.Column(db.Text, nullable=True)
    searched_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))