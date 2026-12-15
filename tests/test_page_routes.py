import pytest

from extensions import db
from models.article import Article
from datetime import datetime
from unittest.mock import patch


@pytest.mark.parametrize(
    "url",
    [
        "/articles",
        "/articles?published_from=2020-01-01",
        "/external-articles",
        "/api-search-histories",
        "/dashboard",
    ]
)
def test_page_routes_success(client, url):
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.parametrize(
    "params",
    [
        {"published_from": "abc"},
        {"published_from": "2026-02-30"},
        {"published_from": "2026-1-1"},
        {"published_to": "invalid-date"},
        {"published_to": "9999-12-31"},
        {
            "published_from": "2026-12-15",
            "published_to": "2026-12-01"
        },
    ]
)
def test_article_list_invalid_dates(client, params):
    response = client.get(
        "/articles",
        query_string=params
    )

    assert response.status_code == 400
    assert response.mimetype == "text/html"

    html = response.get_data(as_text=True)

    assert "エラー 400" in html
    assert "/dashboard" in html


def test_article_detail_success(client):
    article = Article(
        external_article_id=123,
        title="Flask入門",
        url="https://example.com/123",
        author_name="Aki"
    )

    db.session.add(article)
    db.session.commit()

    response = client.get(
        f"/articles/{article.id}"
    )

    assert response.status_code == 200
    assert "Flask入門" in response.get_data(as_text=True)


def test_article_detail_not_found(client):
    response = client.get("/articles/99999")

    assert response.status_code == 404

def test_article_detail_with_invalid_url(client):
    article = Article(
        external_article_id=123,
        title="Flask入門",
        url="javascript:alert(1)",
        author_name="Aki"
    )

    db.session.add(article)
    db.session.commit()

    response = client.get(f"/articles/{article.id}")

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "javascript:" not in html
    assert "有効な記事URLがありません。" in html

def test_article_detail_status_controls(client):
    article = Article(
        external_article_id=123,
        title="Flask入門",
        url="https://example.com/123",
        author_name="Aki",
        is_read=False,
        is_favorite=False
    )

    db.session.add(article)
    db.session.commit()

    response = client.get(f"/articles/{article.id}")

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "js-article-card" in html
    assert "read-button" in html
    assert "favorite-button" in html
    assert f'data-article-id="{article.id}"' in html
    assert 'data-is-read="false"' in html
    assert 'data-is-favorite="false"' in html
    assert "js/articles.js" in html

def test_article_detail_updated_status_controls(client):
    article = Article(
        external_article_id=123,
        title="Flask入門",
        url="https://example.com/123",
        author_name="Aki",
        is_read=True,
        is_favorite=True
    )

    db.session.add(article)
    db.session.commit()

    response = client.get(f"/articles/{article.id}")

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert 'data-is-read="true"' in html
    assert 'data-is-favorite="true"' in html

@pytest.mark.parametrize(
    "page",
    ["list", "detail"]
)
def test_article_datetime_display(client, page):
    article = Article(
        external_article_id=123,
        title="Flask入門",
        url="https://example.com/123",
        author_name="Aki",
        published_at=datetime(2026, 10, 21, 10, 30, 45),
        saved_at=datetime(2026, 12, 15, 8, 20, 35)
    )

    db.session.add(article)
    db.session.commit()

    if page == "list":
        url = "/articles"
    else:
        url = f"/articles/{article.id}"

    response = client.get(url)

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "公開日時" in html
    assert "保存日時" in html
    assert "2026/10/21 10:30:45" in html
    assert "2026/12/15 08:20:35" in html

@pytest.mark.parametrize(
    "url",
    [
        "/not-found",
        "/articles/99999",
    ]
)
def test_page_not_found_error_template(client, url):
    response = client.get(url)

    assert response.status_code == 404
    assert response.mimetype == "text/html"

    html = response.get_data(as_text=True)

    assert "エラー 404" in html
    assert "指定されたページまたは記事が見つかりません。" in html
    assert "/dashboard" in html

@pytest.mark.parametrize(
    "url, service_function",
    [
        ("/articles", "get_articles"),
        ("/dashboard", "get_dashboard_counts"),
        ("/api-search-histories", "get_search_histories"),
        ("/articles/123", "get_article_by_id"),
    ]
)
def test_page_unexpected_error_template(
    client,
    url,
    service_function
):
    with patch(
        f"routes.page_routes.{service_function}",
        side_effect=RuntimeError("internal DB error")
    ):
        response = client.get(url)

    assert response.status_code == 500
    assert response.mimetype == "text/html"

    html = response.get_data(as_text=True)

    assert "エラー 500" in html
    assert "処理中にエラーが発生しました" in html
    assert "internal DB error" not in html
    assert "Traceback" not in html
    assert "/dashboard" in html