from flask import Blueprint, request, current_app
from services.forem_service import search_articles, ForemServiceError
from services.search_history_service import save_search_history

api_bp = Blueprint("api", __name__)

@api_bp.route("/api/external-articles")
def external_articles():
    query = request.args.get("q", "").strip()
    page_value = request.args.get("page", "1")
    per_page_value = request.args.get("per_page", "10")
    top_value = request.args.get("top")

    if not page_value.isdigit():
        return {
            "success": False,
            "message": "pageは1以上の整数を指定してください"
        }, 400
    page = int(page_value)
    if page < 1:
        return {
            "success": False,
            "message": "pageは1以上の整数を指定してください"
        }, 400

    if not per_page_value.isdigit():
        return {
            "success": False,
            "message": "per_pageは1~30の整数を指定してください"
        }, 400
    per_page = int(per_page_value)
    if per_page < 1 or per_page > 30:
        return {
            "success": False,
            "message": "per_pageは1~30の整数を指定してください"
        }, 400

    top_days = None
    if top_value is not None:
        if not top_value.isdigit():
            return {
                "success": False,
                "message": "topは1以上の整数を指定してください"
            }, 400
        top_days = int(top_value)
        if top_days < 1:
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

    return {"articles": articles}
