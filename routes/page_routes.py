from flask import Blueprint, render_template, abort, request
from services.article_service import get_articles, get_article_by_id
from services.search_history_service import get_search_histories
from services.dashboard_service import get_dashboard_counts
from datetime import datetime
from utils.url_utils import is_safe_http_url

page_bp = Blueprint("page", __name__)

@page_bp.app_template_test("safe_http_url")
def safe_http_url(value):
    return is_safe_http_url(value)

def _parse_date(value):
    try:
        parsed_date = datetime.strptime(value, "%Y-%m-%d")

        if parsed_date.date().isoformat() != value:
            return None

        return parsed_date

    except ValueError:
        return None

@page_bp.route("/articles")
def article_list():
    title = request.args.get("title", "")
    author = request.args.get("author", "")
    tags = request.args.get("tags", "")
    published_from = request.args.get("published_from", "")
    published_to = request.args.get("published_to", "")
    read_status = request.args.get("read_status", "")
    favorite_status = request.args.get("favorite_status", "")
    from_date = None
    to_date = None

    if published_from:
        from_date = _parse_date(published_from)

        if from_date is None:
            return render_template(
                "error.html",
                status_code=400,
                message="公開日Fromは正しい日付を指定してください。"
            ), 400

    if published_to:
        to_date = _parse_date(published_to)

        if to_date is None or published_to == "9999-12-31":
            return render_template(
                "error.html",
                status_code=400,
                message="公開日Toは正しい範囲の日付を指定してください。"
            ), 400

    if from_date and to_date and from_date > to_date:
        return render_template(
            "error.html",
            status_code=400,
            message="公開日Fromは公開日To以前の日付を指定してください。"
        ), 400

    articles = get_articles(
        title,
        author,
        tags,
        published_from,
        published_to,
        read_status,
        favorite_status
    )
    return render_template(
        "articles/list.html", articles=articles,
        title=title,
        author=author,
        tags=tags, published_from=published_from, published_to=published_to, read_status=read_status,
        favorite_status=favorite_status
    )

@page_bp.route("/articles/<int:article_id>")
def article_detail(article_id):
    article = get_article_by_id(article_id)

    if article is None:
        abort(404)

    return render_template("articles/detail.html", article=article)

@page_bp.route("/external-articles")
def external_article_search():
    return render_template("external_articles.html")

@page_bp.route("/api-search-histories")
def api_search_history_list():
    histories = get_search_histories()
    return render_template("api_search_histories.html", histories=histories)

@page_bp.route("/dashboard")
def dashboard():
    counts = get_dashboard_counts()
    return render_template("dashboard.html", counts=counts)
