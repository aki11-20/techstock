from models.article import Article
from models.api_search_history import ApiSearchHistory
from extensions import db
from datetime import datetime, timezone, timedelta

def get_dashboard_counts():
    total_articles = db.session.query(Article).count()

    unread_articles = db.session.query(Article).filter(
        Article.is_read == False
    ).count()

    read_articles = db.session.query(Article).filter(
        Article.is_read == True
    ).count()

    favorite_articles = db.session.query(Article).filter(
        Article.is_favorite == True
    ).count()

    japan_timezone = timezone(timedelta(hours=9))
    now_japan = datetime.now(japan_timezone)
    start_of_today_japan = now_japan.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )
    start_of_tomorrow_japan = start_of_today_japan + timedelta(days=1)
    start_of_today_utc = start_of_today_japan.astimezone(timezone.utc)
    start_of_tomorrow_utc = start_of_tomorrow_japan.astimezone(timezone.utc)

    today_saved_articles = db.session.query(Article).filter(
        Article.saved_at >= start_of_today_utc,
        Article.saved_at < start_of_tomorrow_utc
    ).count()

    total_api_searches = db.session.query(ApiSearchHistory).count()

    successful_api_searches = db.session.query(ApiSearchHistory).filter(
        ApiSearchHistory.success == True
    ).count()

    failed_api_searches = db.session.query(ApiSearchHistory).filter(
        ApiSearchHistory.success == False
    ).count()

    return {
        "total_articles": total_articles,
        "unread_articles": unread_articles,
        "read_articles": read_articles,
        "favorite_articles": favorite_articles,
        "today_saved_articles": today_saved_articles,
        "total_api_searches": total_api_searches,
        "successful_api_searches": successful_api_searches,
        "failed_api_searches": failed_api_searches
    }
