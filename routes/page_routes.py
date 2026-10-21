from flask import Blueprint, render_template, abort, request
from services.article_service import get_articles, get_article_by_id
from services.search_history_service import get_search_histories
from services.dashboard_service import get_dashboard_counts

page_bp = Blueprint("page", __name__)

@page_bp.route("/articles")
def article_list():
    title = request.args.get("title", "")
    author = request.args.get("author", "")
    tags = request.args.get("tags", "")
    published_from = request.args.get("published_from", "")
    published_to = request.args.get("published_to", "")
    read_status = request.args.get("read_status", "")
    favorite_status = request.args.get("favorite_status", "")
    if published_from and published_to and published_from > published_to:
        return "公開日Fromは公開日To以前の日付を指定してください。", 400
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
