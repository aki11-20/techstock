import pytest
import requests

from unittest.mock import Mock, patch
from services.forem_service import (
    transform_article,
    search_articles,
    get_article_detail,
    ForemServiceError
)

@pytest.fixture
def article_data():
    return {
        "id": 123,
        "title": "Flask入門",
        "description": "Flaskの基本を学ぶ記事です",
        "tag_list": ["python", "flask"],
        "published_at": "2026-10-21T10:00:00Z",
        "cover_image": "https://example.com/images/flask.png",
        "url": "https://example.com/articles/123",
        "user": {
            "name": "Aki"
        }
    }

def test_transform_article(article_data):
    result = transform_article(article_data)

    assert result["external_article_id"] == 123
    assert result["title"] == "Flask入門"
    assert result["author_name"] == "Aki"
    assert result["url"] == "https://example.com/articles/123"
    assert result["description"] == "Flaskの基本を学ぶ記事です"
    assert result["tags"] == ["python", "flask"]
    assert result["published_at"] == "2026-10-21T10:00:00Z"
    assert result["cover_image_url"] == "https://example.com/images/flask.png"

def test_transform_article_without_id(article_data):
    article_data.pop("id")

    with pytest.raises(
        ForemServiceError,
        match="必須項目がありません: id"
    ):
        transform_article(article_data)

def test_transform_article_with_string_tags(article_data):
    article_data["tag_list"] = "python, flask, api"

    result = transform_article(article_data)

    assert result["tags"] == ["python", "flask", "api"]

def test_transform_article_without_optional_fields(article_data):
    article_data.pop("description")
    article_data.pop("tag_list")
    article_data.pop("published_at")
    article_data.pop("cover_image")

    result = transform_article(article_data)

    assert result["description"] is None
    assert result["tags"] == []
    assert result["published_at"] is None
    assert result["cover_image_url"] is None

@pytest.mark.parametrize(
    "field, value, expected_message",
    [
        ("id", -1, "記事IDが不正です"),
        ("id", "123", "記事IDが不正です"),
        ("id", True, "記事IDが不正です"),
        ("title", 123, "値が不正です: title"),
        ("url", 123, "値が不正です: url"),
        ("user", None, "著者情報がありません"),
        ("user", {"name": ""}, "著者名が不正です"),
        ("tag_list", 123, "タグ形式が不正です"),
        ("tag_list", [123], "タグの値が不正です"),
        ("description", 123, "値が不正です: description"),
        ("published_at", 123, "値が不正です: published_at"),
        ("published_at", "invalid-date", "公開日時が不正です"),
        ("cover_image", 123, "値が不正です: cover_image"),
    ]
)
def test_transform_article_with_invalid_data(
    article_data,
    field,
    value,
    expected_message
):
    article_data[field] = value

    with pytest.raises(
        ForemServiceError,
        match=expected_message
    ) as exc_info:
        transform_article(article_data, http_status=200)

    assert exc_info.value.http_status == 200

def test_search_articles_success(article_data):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [article_data]

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ) as mock_get:
        articles, http_status = search_articles(
            "flask",
            page=2,
            per_page=10,
            top_days=7
        )

    assert http_status == 200
    assert len(articles) == 1
    assert articles[0]["external_article_id"] == 123
    assert articles[0]["title"] == "Flask入門"

    mock_get.assert_called_once_with(
        "https://dev.to/api/articles/search",
        params={
            "q": "flask",
            "page": 2,
            "per_page": 10,
            "top": 7
        },
        headers={
            "Accept": "application/vnd.forem.api-v1+json"
        },
        timeout=10
    )

def test_get_article_detail_success(article_data):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = article_data

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ) as mock_get:
        article, http_status = get_article_detail(123)

    assert http_status == 200
    assert article["external_article_id"] == 123
    assert article["title"] == "Flask入門"

    mock_get.assert_called_once_with(
        "https://dev.to/api/articles/123",
        params=None,
        headers={
            "Accept": "application/vnd.forem.api-v1+json"
        },
        timeout=10
    )

@pytest.mark.parametrize(
    "error, expected_message",
    [
        (
            requests.exceptions.Timeout(),
            "通信がタイムアウトしました"
        ),
        (
            requests.exceptions.ConnectionError(),
            "接続できませんでした"
        ),
        (
            requests.exceptions.RequestException(),
            "通信中にエラーが発生しました"
        ),
    ]
)
def test_search_articles_connection_error(
    error,
    expected_message
):
    with patch(
        "services.forem_service.requests.get",
        side_effect=error
    ) as mock_get:
        with pytest.raises(
            ForemServiceError,
            match=expected_message
        ) as exc_info:
            search_articles("flask")

    assert exc_info.value.http_status is None
    assert mock_get.call_count == 1

@pytest.mark.parametrize(
    "status_code",
    [404, 429, 500]
)
def test_search_articles_http_error(status_code):
    mock_response = Mock()
    mock_response.status_code = status_code

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError(
            response=mock_response
        )
    )

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ) as mock_get:
        with pytest.raises(
            ForemServiceError,
            match="HTTPエラーが発生しました"
        ) as exc_info:
            search_articles("flask")

    assert exc_info.value.http_status == status_code
    assert mock_get.call_count == 1

def test_search_articles_invalid_json():
    mock_response = Mock()
    mock_response.status_code = 200

    mock_response.json.side_effect = (
        requests.exceptions.JSONDecodeError(
            "Invalid JSON",
            "",
            0
        )
    )

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ):
        with pytest.raises(
            ForemServiceError,
            match="不正なJSONが返されました"
        ) as exc_info:
            search_articles("flask")

    assert exc_info.value.http_status == 200


def test_search_articles_invalid_response():
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ):
        with pytest.raises(
            ForemServiceError,
            match="レスポンス形式が不正です"
        ) as exc_info:
            search_articles("flask")

    assert exc_info.value.http_status == 200


def test_get_article_detail_invalid_response():
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = []

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ):
        with pytest.raises(
            ForemServiceError,
            match="記事詳細データ形式が不正です"
        ) as exc_info:
            get_article_detail(123)

    assert exc_info.value.http_status == 200

@pytest.mark.parametrize(
    "invalid_url",
    [
        "javascript:alert(1)",
        "data:text/html,test",
        "file:///etc/passwd",
        "invalid-url",
        "https://",
    ]
)
def test_transform_article_with_invalid_url(
    article_data,
    invalid_url
):
    article_data["url"] = invalid_url

    with pytest.raises(
        ForemServiceError,
        match="記事URLが不正です"
    ):
        transform_article(article_data)


def test_transform_article_with_invalid_cover_url(
    article_data
):
    article_data["cover_image"] = "javascript:alert(1)"

    result = transform_article(article_data)

    assert result["cover_image_url"] is None

def test_get_article_detail_with_mismatched_id(article_data):
    article_data["id"] = 456

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = article_data

    with patch(
        "services.forem_service.requests.get",
        return_value=mock_response
    ) as mock_get:
        with pytest.raises(
            ForemServiceError,
            match="要求した記事IDと一致しません"
        ) as exc_info:
            get_article_detail(123)

    assert exc_info.value.http_status == 200
    mock_get.assert_called_once()

@pytest.mark.parametrize(
    "field, value, expected_message",
    [
        (
            "id",
            2147483648,
            "記事IDが不正です"
        ),
        (
            "title",
            "あ" * 256,
            "記事タイトルが最大文字数を超えています"
        ),
        (
            "user",
            {"name": "あ" * 256},
            "著者名が最大文字数を超えています"
        ),
        (
            "url",
            "https://example.com/" + "a" * 481,
            "記事URLが最大文字数を超えています"
        ),
        (
            "description",
            "あ" * 21846,
            "記事概要が最大容量を超えています"
        ),
        (
            "tag_list",
            ["あ" * 21846],
            "記事タグが最大容量を超えています"
        ),
        (
            "tag_list",
            ["a" * 32768, "b" * 32767],
            "記事タグが最大容量を超えています"
        ),
    ]
)
def test_transform_article_exceeds_database_limits(
    article_data,
    field,
    value,
    expected_message
):
    article_data[field] = value

    with pytest.raises(
        ForemServiceError,
        match=expected_message
    ) as exc_info:
        transform_article(article_data, http_status=200)

    assert exc_info.value.http_status == 200

def test_transform_article_at_database_limits(article_data):
    article_data["id"] = 2147483647
    article_data["title"] = "あ" * 255
    article_data["user"]["name"] = "あ" * 255
    article_data["url"] = "https://example.com/" + "a" * 480
    article_data["description"] = "あ" * 21845
    article_data["tag_list"] = ["a" * 32767, "b" * 32767]
    article_data["cover_image"] = "https://example.com/" + "a" * 480

    result = transform_article(article_data, http_status=200)

    assert result["external_article_id"] == 2147483647
    assert len(result["title"]) == 255
    assert len(result["author_name"]) == 255
    assert len(result["url"]) == 500
    assert len(result["description"].encode("utf-8")) == 65535
    assert len(",".join(result["tags"]).encode("utf-8")) == 65535
    assert len(result["cover_image_url"]) == 500

def test_transform_article_with_too_long_cover_url(article_data):
    article_data["cover_image"] = (
        "https://example.com/" + "a" * 481
    )

    result = transform_article(article_data)

    assert result["cover_image_url"] is None

@pytest.mark.parametrize(
    "field, value",
    [
        ("description", "\ud800"),
        ("tag_list", ["\ud800"]),
    ]
)
def test_transform_article_with_invalid_unicode(
    article_data,
    field,
    value
):
    article_data[field] = value

    with pytest.raises(
        ForemServiceError,
        match="不正な文字が含まれています"
    ) as exc_info:
        transform_article(article_data, http_status=200)

    assert exc_info.value.http_status == 200