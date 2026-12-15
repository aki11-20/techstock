import pytest

from datetime import datetime
from extensions import db
from models.article import Article
from services.article_service import (
    get_articles,
    get_article_by_id,
    get_article_by_external_id,
    get_saved_external_ids,
    save_article,
    update_read_status,
    update_favorite_status
)
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError, IntegrityError


@pytest.fixture
def article_data():
    return {
        "external_article_id": 123,
        "title": "Flask入門",
        "description": "Flaskの基本を学ぶ記事です",
        "author_name": "Aki",
        "tags": ["python", "flask"],
        "published_at": "2026-10-21T10:00:00Z",
        "url": "https://example.com/articles/123",
        "cover_image_url": "https://example.com/images/flask.png"
    }


@pytest.fixture
def saved_article(app, article_data):
    return save_article(article_data)


def test_get_articles_empty(app):
    assert db.engine.dialect.name == "sqlite"
    assert db.engine.url.database == ":memory:"

    articles = get_articles()

    assert articles == []

def test_save_article(app, article_data):
    article = save_article(article_data)

    assert article.id is not None
    assert article.external_article_id == 123
    assert article.title == "Flask入門"
    assert article.description == article_data["description"]
    assert article.author_name == "Aki"
    assert article.tags == "python,flask"
    assert article.url == article_data["url"]
    assert article.cover_image_url == article_data["cover_image_url"]
    assert article.published_at == datetime(2026, 10, 21, 10, 0)
    assert article.is_read is False
    assert article.is_favorite is False
    assert article.saved_at is not None

    db.session.remove()

    stored_article = get_article_by_external_id(123)

    assert stored_article is not None
    assert stored_article.title == "Flask入門"


def test_save_duplicate_article(saved_article, article_data):
    result = save_article(article_data)

    assert result is None
    assert len(get_articles()) == 1

def test_get_article_by_id(saved_article):
    result = get_article_by_id(saved_article.id)

    assert result is not None
    assert result.external_article_id == 123


def test_get_article_by_id_not_found(app):
    result = get_article_by_id(99999)

    assert result is None


def test_get_article_by_external_id(saved_article):
    result = get_article_by_external_id(123)

    assert result is not None
    assert result.id == saved_article.id


def test_get_article_by_external_id_not_found(app):
    result = get_article_by_external_id(99999)

    assert result is None


def test_get_saved_external_ids(saved_article):
    result = get_saved_external_ids([123, 456, 789])

    assert result == {123}


def test_get_saved_external_ids_empty(app):
    result = get_saved_external_ids([])

    assert result == set()

def test_update_read_status(saved_article):
    article_id = saved_article.id

    result = update_read_status(article_id, True)

    assert result.is_read is True

    db.session.remove()

    assert get_article_by_id(article_id).is_read is True

    result = update_read_status(article_id, False)

    assert result.is_read is False

    db.session.remove()

    assert get_article_by_id(article_id).is_read is False


def test_update_read_status_not_found(app):
    result = update_read_status(99999, True)

    assert result is None


def test_update_favorite_status(saved_article):
    article_id = saved_article.id

    result = update_favorite_status(article_id, True)

    assert result.is_favorite is True

    db.session.remove()

    assert get_article_by_id(article_id).is_favorite is True

    result = update_favorite_status(article_id, False)

    assert result.is_favorite is False

    db.session.remove()

    assert get_article_by_id(article_id).is_favorite is False


def test_update_favorite_status_not_found(app):
    result = update_favorite_status(99999, True)

    assert result is None

@pytest.mark.parametrize(
    "filters, expected_count",
    [
        ({"title": "Flask"}, 1),
        ({"title": "Laravel"}, 0),
        ({"author": "Aki"}, 1),
        ({"author": "Other"}, 0),
        ({"tags": "python"}, 1),
        ({"tags": "php"}, 0),
        ({"published_from": "2026-10-21"}, 1),
        ({"published_from": "2026-10-22"}, 0),
        ({"published_to": "2026-10-21"}, 1),
        ({"published_to": "2026-10-20"}, 0),
        ({"read_status": "unread"}, 1),
        ({"read_status": "read"}, 0),
        ({"favorite_status": "favorite"}, 0),
    ]
)
def test_get_articles_with_filters(
    saved_article,
    filters,
    expected_count
):
    articles = get_articles(**filters)

    assert len(articles) == expected_count

def test_get_articles_with_multiple_filters(
    saved_article,
    article_data
):
    update_read_status(saved_article.id, True)
    update_favorite_status(saved_article.id, True)

    other_article_data = {
        **article_data,
        "external_article_id": 456,
        "title": "Flask応用"
    }

    save_article(other_article_data)

    articles = get_articles(
        title="Flask",
        author="Aki",
        tags="python",
        published_from="2026-10-01",
        published_to="2026-10-31",
        read_status="read",
        favorite_status="favorite"
    )

    assert len(articles) == 1
    assert articles[0].external_article_id == 123

def test_get_articles_order(saved_article, article_data):
    saved_article.saved_at = datetime(2026, 10, 21, 10, 0)
    db.session.commit()

    second_article_data = {
        **article_data,
        "external_article_id": 456
    }

    second_article = save_article(second_article_data)
    second_article.saved_at = datetime(2026, 10, 22, 10, 0)
    db.session.commit()

    articles = get_articles()

    assert [
        article.external_article_id
        for article in articles
    ] == [456, 123]

def test_save_article_rollback(app, article_data):
    with patch.object(
        db.session,
        "commit",
        side_effect=SQLAlchemyError("DB commit error")
    ), patch.object(
        db.session,
        "rollback",
        wraps=db.session.rollback
    ) as mock_rollback:
        with pytest.raises(SQLAlchemyError):
            save_article(article_data)

        mock_rollback.assert_called_once()

    assert get_articles() == []

    article = save_article(article_data)

    assert article is not None
    assert article.external_article_id == 123
    assert len(get_articles()) == 1

@pytest.mark.parametrize(
    "update_function, field",
    [
        (update_read_status, "is_read"),
        (update_favorite_status, "is_favorite"),
    ]
)
def test_update_article_status_rollback(
    saved_article,
    update_function,
    field
):
    article_id = saved_article.id

    with patch.object(
        db.session,
        "commit",
        side_effect=SQLAlchemyError("DB commit error")
    ), patch.object(
        db.session,
        "rollback",
        wraps=db.session.rollback
    ) as mock_rollback:
        with pytest.raises(SQLAlchemyError):
            update_function(article_id, True)

        mock_rollback.assert_called_once()

    article = get_article_by_id(article_id)

    assert getattr(article, field) is False

    result = update_function(article_id, True)

    assert getattr(result, field) is True

    db.session.remove()

    article = get_article_by_id(article_id)

    assert getattr(article, field) is True

def test_article_unique_constraint(
    saved_article,
    article_data
):
    duplicate = Article(
        external_article_id=123,
        title=article_data["title"],
        author_name=article_data["author_name"],
        url=article_data["url"]
    )

    db.session.add(duplicate)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()

    articles = get_articles()

    assert len(articles) == 1
    assert articles[0].external_article_id == 123

def test_save_article_duplicate_race(
    saved_article,
    article_data
):
    with patch(
        "services.article_service.get_article_by_external_id",
        side_effect=[None, saved_article]
    ) as mock_get, patch.object(
        db.session,
        "rollback",
        wraps=db.session.rollback
    ) as mock_rollback:
        result = save_article(article_data)

    assert result is None
    assert mock_get.call_count == 2
    mock_rollback.assert_called_once()

    articles = get_articles()

    assert len(articles) == 1
    assert articles[0].external_article_id == 123