import requests

BASE_URL = "https://dev.to/api"

class ForemServiceError(Exception):
    def __init__(self, message, http_status=None):
        super().__init__(message)
        self.http_status = http_status

def transform_article(article, http_status=None):
    required_fields = ["id", "title", "url"]

    for field in required_fields:
        if not article.get(field):
            raise ForemServiceError(
                f"Forem APIの記事データに必須項目がありません: {field}", http_status
            )

    if not isinstance(article.get("user"), dict):
        raise ForemServiceError("Forem APIの記事データに著者情報がありません", http_status)

    if not article["user"].get("name"):
        raise ForemServiceError("Forem APIの記事データに著者名がありません", http_status)

    tag_list = article.get("tag_list", [])
    if isinstance(tag_list, str):
        tag_list = [tag.strip() for tag in tag_list.split(",")]

    if not isinstance(tag_list, list):
        raise ForemServiceError("Forem APIの記事データのタグ形式が不正です", http_status)

    return {
        "external_article_id": article["id"],
        "title": article["title"],
        "description": article.get("description"),
        "author_name": article["user"]["name"],
        "tags": tag_list,
        "published_at": article.get("published_at"),
        "url": article["url"],
        "cover_image_url": article.get("cover_image")
    }
def get_article_detail(external_article_id):
    url = f"{BASE_URL}/articles/{external_article_id}"

    headers = {
        "Accept": "application/vnd.forem.api-v1+json"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout:
        raise ForemServiceError("Forem APIとの通信がタイムアウトしました")
    except requests.exceptions.HTTPError as e:
        raise ForemServiceError(
            f"Forem APIでHTTPエラーが発生しました: {e.response.status_code}", e.response.status_code
        )
    except requests.exceptions.ConnectionError:
        raise ForemServiceError("Forem APIに接続できませんでした")
    except requests.exceptions.JSONDecodeError:
        raise ForemServiceError(
            "Forem APIから不正なJSONが返されました", response.status_code
        )

    if not isinstance(data, dict):
        raise ForemServiceError(
            "Forem APIの記事詳細データ形式が不正です", response.status_code
        )

    transformed_article = transform_article(data, response.status_code)

    return transformed_article, response.status_code

def search_articles(query, page=1, per_page=10, top_days=None):
    url = f"{BASE_URL}/articles/search"
    params = {
        "q": query,
        "page": page,
        "per_page": per_page
    }
    if top_days is not None:
        params["top"] = top_days
    headers = {
        "Accept": "application/vnd.forem.api-v1+json"
    }
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ForemServiceError("Forem APIのレスポンス形式が不正です", response.status_code)

        transformed_articles = []

        for article in data:
            if not isinstance(article, dict):
                raise ForemServiceError("Forem APIの記事データ形式が不正です", response.status_code)

            transformed_articles.append(transform_article(article, response.status_code))

        return transformed_articles, response.status_code

    except requests.exceptions.Timeout:
        raise ForemServiceError("Forem APIとの通信がタイムアウトしました")
    except requests.exceptions.HTTPError as e:
        raise ForemServiceError(
            f"Forem APIでHTTPエラーが発生しました: {e.response.status_code}", e.response.status_code
        )
    except requests.exceptions.ConnectionError:
        raise ForemServiceError("Forem APIに接続できませんでした")
    except requests.exceptions.JSONDecodeError:
        raise ForemServiceError("Forem APIから不正なJSONが返されました", response.status_code)
