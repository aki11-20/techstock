from models.api_search_history import ApiSearchHistory
from extensions import db

def save_search_history(
    query,
    top_days,
    page,
    per_page,
    result_count,
    http_status,
    success,
    error_message=None
):
    history = ApiSearchHistory(
        query=query,
        top_days=top_days,
        page=page,
        per_page=per_page,
        result_count=result_count,
        http_status=http_status,
        success=success,
        error_message=error_message
    )

    try:
        db.session.add(history)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

def get_search_histories():
    statement = db.select(ApiSearchHistory).order_by(
        ApiSearchHistory.searched_at.desc()
    )

    histories = db.session.execute(statement).scalars().all()

    return histories
