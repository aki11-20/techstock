import pytest

from extensions import db
from models.article import Article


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