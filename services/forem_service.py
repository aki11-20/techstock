import requests

from datetime import datetime
from utils.url_utils import is_safe_http_url

BASE_URL = "https://dev.to/api"

MAX_ARTICLE_ID = 2147483647
MAX_TITLE_LENGTH = 255
MAX_AUTHOR_NAME_LENGTH = 255
MAX_URL_LENGTH = 500
MAX_TEXT_BYTES = 65535

class ForemServiceError(Exception):
    def __init__(self, message, http_status=None):
        super().__init__(message)
        self.http_status = http_status

def transform_article(article, http_status=None):
    if not isinstance(article, dict):
        raise ForemServiceError(
            "Forem APIの記事データ形式が不正です", http_status
        )

    required_fields = ["id", "title", "url"]

    for field in required_fields:
        if not article.get(field):
            raise ForemServiceError(
                f"Forem APIの記事データに必須項目がありません: {field}", http_status
            )

    if (
        type(article["id"]) is not int
        or not 1 <= article["id"] <= MAX_ARTICLE_ID
    ):
        raise ForemServiceError(
            "Forem APIの記事IDが不正です", http_status
        )

    for field in ["title", "url"]:
        if not isinstance(article[field], str) or not article[field].strip():
            raise ForemServiceError(
                f"Forem APIの記事データの値が不正です: {field}", http_status
            )

    if len(article["title"]) > MAX_TITLE_LENGTH:
        raise ForemServiceError(
            "Forem APIの記事タイトルが最大文字数を超えています",
            http_status
        )

    if len(article["url"]) > MAX_URL_LENGTH:
        raise ForemServiceError(
            "Forem APIの記事URLが最大文字数を超えています",
            http_status
        )

    if not is_safe_http_url(article["url"]):
        raise ForemServiceError(
            "Forem APIの記事URLが不正です",
            http_status
        )

    if not isinstance(article.get("user"), dict):
        raise ForemServiceError("Forem APIの記事データに著者情報がありません", http_status)

    author_name = article["user"].get("name")

    if not isinstance(author_name, str) or not author_name.strip():
        raise ForemServiceError(
            "Forem APIの記事データの著者名が不正です", http_status
        )

    if len(author_name) > MAX_AUTHOR_NAME_LENGTH:
        raise ForemServiceError(
            "Forem APIの記事データの著者名が最大文字数を超えています",
            http_status
        )


    tag_list = article.get("tag_list", [])

    if isinstance(tag_list, str):
        tag_list = [tag.strip() for tag in tag_list.split(",") if tag.strip()]

    if not isinstance(tag_list, list):
        raise ForemServiceError(
            "Forem APIの記事データのタグ形式が不正です", http_status
        )

    if not all(isinstance(tag, str) for tag in tag_list):
        raise ForemServiceError(
            "Forem APIの記事データのタグの値が不正です", http_status
        )

    for field in ["description", "published_at", "cover_image"]:
        value = article.get(field)

        if value is not None and not isinstance(value, str):
            raise ForemServiceError(
                f"Forem APIの記事データの値が不正です: {field}", http_status
            )

    cover_image_url = article.get("cover_image")

    if (
        not is_safe_http_url(cover_image_url)
        or len(cover_image_url) > MAX_URL_LENGTH
    ):
        cover_image_url = None

    published_at = article.get("published_at")

    if published_at is not None:
        try:
            datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            )
        except ValueError as e:
            raise ForemServiceError(
                "Forem APIの記事データの公開日時が不正です",
                http_status
            ) from e

    description = article.get("description")

    try:
        if (
            description is not None
            and len(description.encode("utf-8")) > MAX_TEXT_BYTES
        ):
            raise ForemServiceError(
                "Forem APIの記事概要が最大容量を超えています",
                http_status
            )

        if len(",".join(tag_list).encode("utf-8")) > MAX_TEXT_BYTES:
            raise ForemServiceError(
                "Forem APIの記事タグが最大容量を超えています",
                http_status
            )

    except UnicodeEncodeError as e:
        raise ForemServiceError(
            "Forem APIの記事データに不正な文字が含まれています",
            http_status
        ) from e

    return {
        "external_article_id": article["id"],
        "title": article["title"],
        "description": article.get("description"),
        "author_name": author_name,
        "tags": tag_list,
        "published_at": published_at,
        "url": article["url"],
        "cover_image_url": cover_image_url
    }

def _request_json(url, params=None):
    headers = {
        "Accept": "application/vnd.forem.api-v1+json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout as e:
        raise ForemServiceError(
            "Forem APIとの通信がタイムアウトしました"
        ) from e

    except requests.exceptions.HTTPError as e:
        http_status = (
            e.response.status_code
            if e.response is not None
            else None
        )

        raise ForemServiceError(
            f"Forem APIでHTTPエラーが発生しました: {http_status}",
            http_status
        ) from e

    except requests.exceptions.ConnectionError as e:
        raise ForemServiceError(
            "Forem APIに接続できませんでした"
        ) from e

    except requests.exceptions.JSONDecodeError as e:
        raise ForemServiceError(
            "Forem APIから不正なJSONが返されました",
            response.status_code
        ) from e

    except requests.exceptions.RequestException as e:
        raise ForemServiceError(
            "Forem APIとの通信中にエラーが発生しました"
        ) from e

    return data, response.status_code

def get_article_detail(external_article_id):
    url = f"{BASE_URL}/articles/{external_article_id}"

    data, http_status = _request_json(url)

    if not isinstance(data, dict):
        raise ForemServiceError(
            "Forem APIの記事詳細データ形式が不正です",
            http_status
        )

    transformed_article = transform_article(data, http_status)

    if transformed_article["external_article_id"] != external_article_id:
        raise ForemServiceError(
            "Forem APIから取得した記事IDが要求した記事IDと一致しません",
            http_status
        )

    return transformed_article, http_status

def search_articles(query, page=1, per_page=10, top_days=None):
    url = f"{BASE_URL}/articles/search"

    params = {
        "q": query,
        "page": page,
        "per_page": per_page
    }

    if top_days is not None:
        params["top"] = top_days

    data, http_status = _request_json(url, params=params)

    if not isinstance(data, list):
        raise ForemServiceError(
            "Forem APIのレスポンス形式が不正です", http_status
        )

    transformed_articles = []

    for article in data:
        transformed_articles.append(
            transform_article(article, http_status)
        )

    return transformed_articles, http_status