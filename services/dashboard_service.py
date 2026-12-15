from models.article import Article
from models.api_search_history import ApiSearchHistory
from extensions import db
from datetime import datetime, timezone, timedelta
from sqlalchemy import func, case


def get_dashboard_counts():
    japan_timezone = timezone(timedelta(hours=9))
    now_japan = datetime.now(japan_timezone)

    start_of_today_japan = now_japan.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    start_of_tomorrow_japan = (
        start_of_today_japan + timedelta(days=1)
    )

    start_of_today_utc = start_of_today_japan.astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    start_of_tomorrow_utc = start_of_tomorrow_japan.astimezone(
        timezone.utc
    ).replace(tzinfo=None)

    article_statement = db.select(
        func.count(Article.id),
        func.count(case((Article.is_read.is_(False), 1))),
        func.count(case((Article.is_read.is_(True), 1))),
        func.count(case((Article.is_favorite.is_(True), 1))),
        func.count(
            case((
                (Article.saved_at >= start_of_today_utc)
                & (Article.saved_at < start_of_tomorrow_utc),
                1
            ))
        )
    )

    (
        total_articles,
        unread_articles,
        read_articles,
        favorite_articles,
        today_saved_articles
    ) = db.session.execute(article_statement).one()

    history_statement = db.select(
        func.count(ApiSearchHistory.id),
        func.count(case((ApiSearchHistory.success.is_(True), 1))),
        func.count(case((ApiSearchHistory.success.is_(False), 1)))
    )

    (
        total_api_searches,
        successful_api_searches,
        failed_api_searches
    ) = db.session.execute(history_statement).one()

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