import pytest

from unittest.mock import patch
from extensions import db
from models.api_search_history import ApiSearchHistory
from services.article_service import (
    save_article,
    get_article_by_id,
    get_article_by_external_id,
    get_articles
)
from services.forem_service import ForemServiceError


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
        "cover_image_url": None
    }


@pytest.fixture
def saved_article(app, article_data):
    return save_article(article_data)

def test_external_articles_success(
    client,
    article_data,
    saved_article
):
    other_article = {
        **article_data,
        "external_article_id": 456
    }

    with patch(
        "routes.api_routes.search_articles",
        return_value=([article_data, other_article], 200)
    ) as mock_search:
        response = client.get(
            "/api/external-articles"
            "?q=flask&page=2&per_page=10&top=7"
        )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data["articles"]) == 2
    assert data["articles"][0]["is_saved"] is True
    assert data["articles"][1]["is_saved"] is False

    mock_search.assert_called_once_with(
        "flask", 2, 10, 7
    )

    history = db.session.execute(
        db.select(ApiSearchHistory)
    ).scalar_one()

    assert history.query == "flask"
    assert history.top_days == 7
    assert history.page == 2
    assert history.per_page == 10
    assert history.result_count == 2
    assert history.http_status == 200
    assert history.success is True

@pytest.mark.parametrize(
    "params",
    [
        {},
        {"q": ""},
        {"q": "   "},
        {"q": "a" * 101},
        {"q": "flask", "page": "0"},
        {"q": "flask", "page": "-1"},
        {"q": "flask", "page": "abc"},
        {"q": "flask", "page": "1.5"},
        {"q": "flask", "per_page": "0"},
        {"q": "flask", "per_page": "31"},
        {"q": "flask", "per_page": "abc"},
        {"q": "flask", "top": "0"},
        {"q": "flask", "top": "-1"},
        {"q": "flask", "top": "abc"},
    ]
)
def test_external_articles_invalid_params(
    client,
    params
):
    with patch(
        "routes.api_routes.search_articles"
    ) as mock_search:
        response = client.get(
            "/api/external-articles",
            query_string=params
        )

    assert response.status_code == 400
    assert response.get_json()["success"] is False

    mock_search.assert_not_called()

@pytest.mark.parametrize(
    "http_status",
    [None, 429, 500]
)
def test_external_articles_api_error(
    client,
    http_status
):
    with patch(
        "routes.api_routes.search_articles",
        side_effect=ForemServiceError(
            "外部APIエラー",
            http_status
        )
    ):
        response = client.get(
            "/api/external-articles?q=flask"
        )

    assert response.status_code == 502
    assert response.get_json()["success"] is False

    history = db.session.execute(
        db.select(ApiSearchHistory)
    ).scalar_one()

    assert history.query == "flask"
    assert history.result_count == 0
    assert history.http_status == http_status
    assert history.success is False
    assert history.error_message == "外部APIエラー"

def test_save_external_article_success(
    client,
    article_data
):
    with patch(
        "routes.api_routes.get_article_detail",
        return_value=(article_data, 200)
    ) as mock_detail:
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 201
    assert response.get_json()["success"] is True

    mock_detail.assert_called_once_with(123)

    article = get_article_by_external_id(123)

    assert article is not None
    assert article.title == "Flask入門"


def test_save_external_article_duplicate(
    client,
    saved_article
):
    with patch(
        "routes.api_routes.get_article_detail"
    ) as mock_detail:
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 409
    assert response.get_json()["success"] is False
    assert len(get_articles()) == 1

    mock_detail.assert_not_called()

@pytest.mark.parametrize(
    "external_id",
    ["0", "-1", "abc", "1.5", "2147483648"]
)
def test_save_external_article_invalid_id(
    client,
    external_id
):
    with patch(
        "routes.api_routes.get_article_detail"
    ) as mock_detail:
        response = client.post(
            f"/api/external-articles/{external_id}/save"
        )

    assert response.status_code == 400

    mock_detail.assert_not_called()


def test_save_external_article_api_error(client):
    with patch(
        "routes.api_routes.get_article_detail",
        side_effect=ForemServiceError(
            "記事取得エラー", 404
        )
    ):
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 502
    assert response.get_json()["success"] is False
    assert get_articles() == []

@pytest.mark.parametrize(
    "endpoint, field",
    [
        ("read", "is_read"),
        ("favorite", "is_favorite"),
    ]
)
def test_update_article_status_success(
    client,
    saved_article,
    endpoint,
    field
):
    article_id = saved_article.id

    for value in [True, False]:
        response = client.patch(
            f"/api/articles/{article_id}/{endpoint}",
            json={field: value}
        )

        assert response.status_code == 200
        assert response.get_json()["success"] is True
        assert response.get_json()[field] is value

        db.session.remove()

        article = get_article_by_id(article_id)

        assert getattr(article, field) is value


@pytest.mark.parametrize(
    "endpoint, field",
    [
        ("read", "is_read"),
        ("favorite", "is_favorite"),
    ]
)
def test_update_article_status_not_found(
    client,
    endpoint,
    field
):
    response = client.patch(
        f"/api/articles/99999/{endpoint}",
        json={field: True}
    )

    assert response.status_code == 404
    assert response.get_json()["success"] is False

@pytest.mark.parametrize(
    "endpoint, field",
    [
        ("read", "is_read"),
        ("favorite", "is_favorite"),
    ]
)
@pytest.mark.parametrize(
    "invalid_value",
    ["true", "false", 1, 0, None]
)
def test_update_article_status_invalid_value(
    client,
    saved_article,
    endpoint,
    field,
    invalid_value
):
    response = client.patch(
        f"/api/articles/{saved_article.id}/{endpoint}",
        json={field: invalid_value}
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False
    assert getattr(saved_article, field) is False


@pytest.mark.parametrize(
    "endpoint",
    ["read", "favorite"]
)
@pytest.mark.parametrize(
    "payload",
    [{}, [], "invalid"]
)
def test_update_article_status_invalid_json(
    client,
    saved_article,
    endpoint,
    payload
):
    response = client.patch(
        f"/api/articles/{saved_article.id}/{endpoint}",
        json=payload
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False

def test_save_external_article_duplicate_check_error(client):
    with patch(
        "routes.api_routes.get_article_by_external_id",
        side_effect=RuntimeError("DB error")
    ), patch(
        "routes.api_routes.get_article_detail"
    ) as mock_detail:
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 500
    assert response.get_json()["success"] is False
    assert response.get_json()["message"] == (
        "保存済み記事の確認に失敗しました"
    )

    mock_detail.assert_not_called()

def test_save_external_article_duplicate_in_service(
    client,
    article_data
):
    with patch(
        "routes.api_routes.get_article_detail",
        return_value=(article_data, 200)
    ), patch(
        "routes.api_routes.save_article",
        return_value=None
    ) as mock_save:
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 409
    assert response.get_json()["success"] is False
    assert response.get_json()["message"] == (
        "この記事はすでに保存されています"
    )

    mock_save.assert_called_once_with(article_data)

def test_external_articles_unexpected_error(client):
    with patch(
        "routes.api_routes.search_articles",
        side_effect=RuntimeError("internal error")
    ):
        response = client.get(
            "/api/external-articles?q=flask"
        )

    assert response.status_code == 500
    assert response.is_json
    assert response.get_json()["success"] is False
    assert response.get_json()["message"] == (
        "外部記事の検索中にエラーが発生しました"
    )

    history = db.session.execute(
        db.select(ApiSearchHistory)
    ).scalar_one()

    assert history.query == "flask"
    assert history.result_count == 0
    assert history.http_status is None
    assert history.success is False
    assert history.error_message == (
        "外部API検索中に想定外のエラーが発生しました"
    )

    assert "internal error" not in response.get_data(
        as_text=True
    )

@pytest.mark.parametrize(
    "search_success",
    [True, False]
)
def test_external_articles_history_save_error(
    client,
    article_data,
    search_success
):
    with patch(
        "routes.api_routes.search_articles"
    ) as mock_search, patch(
        "routes.api_routes.save_search_history",
        side_effect=RuntimeError("history DB error")
    ) as mock_history:

        if search_success:
            mock_search.return_value = (
                [article_data], 200
            )
        else:
            mock_search.side_effect = ForemServiceError(
                "外部APIエラー", 429
            )

        response = client.get(
            "/api/external-articles?q=flask"
        )

    if search_success:
        assert response.status_code == 200
        assert len(response.get_json()["articles"]) == 1
    else:
        assert response.status_code == 502
        assert response.get_json()["success"] is False

    mock_history.assert_called_once()

@pytest.mark.parametrize(
    "method, path, expected_status",
    [
        ("GET", "/api/not-found", 404),
        ("POST", "/api/external-articles", 405),
    ]
)
def test_api_http_error_json(
    client,
    method,
    path,
    expected_status
):
    response = client.open(path, method=method)

    assert response.status_code == expected_status
    assert response.is_json

    data = response.get_json()

    assert data["success"] is False
    assert data["message"]

    if expected_status == 405:
        assert "GET" in response.headers["Allow"]

def test_api_unexpected_error_json(client):
    with patch(
        "routes.api_routes.get_article_detail",
        side_effect=RuntimeError("internal error")
    ):
        response = client.post(
            "/api/external-articles/123/save"
        )

    assert response.status_code == 500
    assert response.is_json
    assert response.get_json()["success"] is False

    assert "internal error" not in response.get_data(
        as_text=True
    )

def test_external_articles_success_logs(
    client,
    article_data,
    caplog
):
    with caplog.at_level("INFO"):
        with patch(
            "routes.api_routes.search_articles",
            return_value=([article_data], 200)
        ):
            response = client.get(
                "/api/external-articles?q=flask"
            )

    assert response.status_code == 200
    assert "外部API検索開始" in caplog.text
    assert "外部API検索終了" in caplog.text
    assert "query='flask'" in caplog.text
    assert "http_status=200" in caplog.text
    assert "result_count=1" in caplog.text
    assert "success=True" in caplog.text

def test_external_articles_error_logs(client, caplog):
    with caplog.at_level("INFO"):
        with patch(
            "routes.api_routes.search_articles",
            side_effect=ForemServiceError(
                "通信がタイムアウトしました"
            )
        ):
            response = client.get(
                "/api/external-articles?q=flask"
            )

    assert response.status_code == 502
    assert "外部API検索開始" in caplog.text
    assert "外部API検索終了" in caplog.text
    assert "http_status=None" in caplog.text
    assert "result_count=0" in caplog.text
    assert "success=False" in caplog.text
    assert "タイムアウト" in caplog.text

def test_save_external_article_logs(
    client,
    article_data,
    caplog
):
    with caplog.at_level("INFO"):
        with patch(
            "routes.api_routes.get_article_detail",
            return_value=(article_data, 200)
        ) as mock_detail:
            first_response = client.post(
                "/api/external-articles/123/save"
            )

            second_response = client.post(
                "/api/external-articles/123/save"
            )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert "記事保存成功" in caplog.text
    assert "重複保存を検知しました" in caplog.text
    assert "external_article_id=123" in caplog.text

    mock_detail.assert_called_once_with(123)

@pytest.mark.parametrize(
    "endpoint, field, expected_log",
    [
        ("read", "is_read", "既読状態更新成功"),
        (
            "favorite",
            "is_favorite",
            "お気に入り状態更新成功"
        ),
    ]
)
def test_update_article_status_logs(
    client,
    saved_article,
    endpoint,
    field,
    expected_log,
    caplog
):
    article_id = saved_article.id

    with caplog.at_level("INFO"):
        response = client.patch(
            f"/api/articles/{article_id}/{endpoint}",
            json={field: True}
        )

    assert response.status_code == 200
    assert expected_log in caplog.text
    assert f"article_id={article_id}" in caplog.text
    assert f"{field}=True" in caplog.text