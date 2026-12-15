from flask import Blueprint, request, current_app
from services.forem_service import search_articles, get_article_detail, ForemServiceError
from services.search_history_service import save_search_history
from services.article_service import (
    save_article,
    get_saved_external_ids,
    update_read_status,
    update_favorite_status
)

api_bp = Blueprint("api", __name__)

def _parse_positive_int(value, max_value=2147483647):
    if not isinstance(value, str):
        return None

    if not value.isascii() or not value.isdigit():
        return None

    try:
        number = int(value)
    except ValueError:
        return None

    if number < 1 or number > max_value:
        return None

    return number

@api_bp.route("/api/external-articles")
def external_articles():
    query = request.args.get("q", "").strip()

    page = _parse_positive_int(
        request.args.get("page", "1")
    )

    per_page = _parse_positive_int(
        request.args.get("per_page", "10"),
        max_value=30
    )

    top_value = request.args.get("top")

    if page is None:
        return {
            "success": False,
            "message": "pageは1以上の整数を指定してください"
        }, 400

    if per_page is None:
        return {
            "success": False,
            "message": "per_pageは1~30の整数を指定してください"
        }, 400

    top_days = None

    if top_value is not None:
        top_days = _parse_positive_int(top_value)

        if top_days is None:
            return {
                "success": False,
                "message": "topは1以上の整数を指定してください"
            }, 400

    if not query:
        return {
            "success": False,
            "message": "検索キーワードは必須です"
        }, 400
    if len(query) > 100:
        return {
            "success": False,
            "message": "検索キーワードは100文字以内で指定してください"
        }, 400

    try:
        articles, http_status = search_articles(query, page, per_page, top_days)

        try:
            save_search_history(
                query,
                top_days,
                page,
                per_page,
                len(articles),
                http_status,
                True,
                None
            )
        except Exception:
            current_app.logger.exception("検索履歴の保存に失敗しました")

    except ForemServiceError as e:
        current_app.logger.error(f"Forem API検索エラー: {e}")

        try:
            save_search_history(
                query,
                top_days,
                page,
                per_page,
                0,
                e.http_status,
                False,
                str(e)
            )
        except Exception:
            current_app.logger.exception("検索履歴の保存に失敗しました")

        return {
            "success": False,
            "message": "外部記事の取得に失敗しました"
        }, 502

    external_article_ids = [
        article["external_article_id"]
        for article in articles
    ]

    try:
        saved_external_ids = get_saved_external_ids(
            external_article_ids
        )
    except Exception:
        current_app.logger.exception("保存済み記事の確認に失敗しました")

        return {
            "success": False,
            "message": "保存済み記事の確認に失敗しました"
        }, 500

    for article in articles:
        article["is_saved"] = (
            article["external_article_id"] in saved_external_ids
        )

    return {"articles": articles}

@api_bp.route("/api/external-articles/<external_article_id>/save", methods=["POST"])
def save_external_article(external_article_id):
    external_article_id = _parse_positive_int(
        external_article_id
    )

    if external_article_id is None:
        return {
            "success": False,
            "message": "external_article_idは1以上の整数を指定してください"
        }, 400

    try:
        article_data, _ = get_article_detail(external_article_id)

    except ForemServiceError as e:
        current_app.logger.error(f"Forem API記事取得エラー: {e}")

        return {
            "success": False,
            "message": "外部記事の取得に失敗しました"
        }, 502

    try:
        saved_article = save_article(article_data)
    except Exception:
        current_app.logger.exception("記事の保存に失敗しました")
        return {
            "success": False,
            "message": "記事の保存に失敗しました"
        }, 500

    if saved_article is None:
        return {
            "success": False,
            "message": "この記事はすでに保存されています"
        }, 409
    return {
        "success": True,
        "message": "記事を保存しました"
    }, 201

@api_bp.route("/api/articles/<article_id>/read", methods=["PATCH"])
def update_article_read(article_id):
    article_id = _parse_positive_int(article_id)

    if article_id is None:
        return {
            "success": False,
            "message": "article_idは1以上の整数を指定してください"
        }, 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "JSON形式でデータを送信してください"
        }, 400

    if "is_read" not in data or not isinstance(data["is_read"], bool):
        return {
            "success": False,
            "message": "is_readはtrueまたはfalseを指定してください"
        }, 400

    try:
        article = update_read_status(article_id, data["is_read"])
    except Exception:
        current_app.logger.exception("既読状態の更新に失敗しました")
        return {
            "success": False,
            "message": "既読状態の更新に失敗しました"
        }, 500

    if article is None:
        return {
            "success": False,
            "message": "記事が見つかりません"
        }, 404

    return {
        "success": True,
        "message": "既読状態を更新しました",
        "is_read": article.is_read
    }

@api_bp.route("/api/articles/<article_id>/favorite", methods=["PATCH"])
def update_article_favorite(article_id):
    article_id = _parse_positive_int(article_id)

    if article_id is None:
        return {
            "success": False,
            "message": "article_idは1以上の整数を指定してください"
        }, 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "JSON形式でデータを送信してください"
        }, 400

    if "is_favorite" not in data or not isinstance(data["is_favorite"], bool):
        return {
            "success": False,
            "message": "is_favoriteはtrueまたはfalseを指定してください"
        }, 400

    try:
        article = update_favorite_status(article_id, data["is_favorite"])
    except Exception:
        current_app.logger.exception("お気に入り状態の更新に失敗しました")
        return {
            "success": False,
            "message": "お気に入り状態の更新に失敗しました"
        }, 500

    if article is None:
        return {
            "success": False,
            "message": "記事が見つかりません"
        }, 404

    return {
        "success": True,
        "message": "お気に入り状態を更新しました",
        "is_favorite": article.is_favorite
    }
