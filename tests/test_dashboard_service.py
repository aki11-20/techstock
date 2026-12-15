from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from extensions import db
from models.article import Article
from services.dashboard_service import get_dashboard_counts
from services.search_history_service import save_search_history


def test_get_dashboard_counts_empty(app):
    counts = get_dashboard_counts()

    assert counts == {
        "total_articles": 0,
        "unread_articles": 0,
        "read_articles": 0,
        "favorite_articles": 0,
        "today_saved_articles": 0,
        "total_api_searches": 0,
        "successful_api_searches": 0,
        "failed_api_searches": 0
    }


def test_get_dashboard_counts(app):
    articles = [
        Article(
            external_article_id=123,
            title="Flask入門",
            url="https://example.com/123",
            author_name="Aki",
            is_read=True,
            is_favorite=True,
            saved_at=datetime(2026, 12, 14, 15, 0)
        ),
        Article(
            external_article_id=456,
            title="Python入門",
            url="https://example.com/456",
            author_name="Aki",
            is_read=False,
            is_favorite=False,
            saved_at=datetime(2026, 12, 14, 14, 59, 59)
        ),
        Article(
            external_article_id=789,
            title="API入門",
            url="https://example.com/789",
            author_name="Aki",
            is_read=False,
            is_favorite=True,
            saved_at=datetime(2026, 12, 15, 15, 0)
        )
    ]

    db.session.add_all(articles)
    db.session.commit()

    save_search_history(
        "flask", None, 1, 10, 3, 200, True, None
    )

    save_search_history(
        "python", None, 1, 10, 0, 500, False,
        "APIエラー"
    )

    fixed_now = datetime(
        2026, 12, 15, 12, 0,
        tzinfo=timezone(timedelta(hours=9))
    )

    with patch(
        "services.dashboard_service.datetime"
    ) as mock_datetime:
        mock_datetime.now.return_value = fixed_now

        counts = get_dashboard_counts()

    assert counts == {
        "total_articles": 3,
        "unread_articles": 2,
        "read_articles": 1,
        "favorite_articles": 2,
        "today_saved_articles": 1,
        "total_api_searches": 2,
        "successful_api_searches": 1,
        "failed_api_searches": 1
    }