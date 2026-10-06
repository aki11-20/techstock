from models.article import Article
from extensions import db
from datetime import datetime, timedelta

def get_articles(
    title="",
    author="",
    tags="",
    published_from="",
    published_to="",
    read_status="",
    favorite_status=""
):
    query = Article.query

    if title:
        query = query.filter(Article.title.like(f"%{title}%"))

    if author:
        query = query.filter(Article.author_name.like(f"%{author}%"))

    if tags:
        query = query.filter(Article.tags.like(f"%{tags}%"))

    if published_from:
        from_date = datetime.strptime(published_from, "%Y-%m-%d")
        query = query.filter(Article.published_at >= from_date)

    if published_to:
        to_date = datetime.strptime(published_to, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(Article.published_at < to_date)
    
    if read_status == "unread":
        query = query.filter(Article.is_read == False)
    
    if read_status == "read":
        query = query.filter(Article.is_read == True)
    
    if favorite_status == "favorite":
        query = query.filter(Article.is_favorite == True)

    return query.order_by(
        Article.saved_at.desc(),
        Article.id.desc()
    ).all()

def get_article_by_id(article_id):
    return Article.query.get(article_id)

def get_article_by_external_id(external_article_id):
    return Article.query.filter_by(
        external_article_id=external_article_id
    ).first()

def update_read_status(article_id, is_read):
    article = get_article_by_id(article_id)

    if article is None:
        return None

    article.is_read = is_read

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return article

def update_favorite_status(article_id, is_favorite):
    article = get_article_by_id(article_id)

    if article is None:
        return None

    article.is_favorite = is_favorite

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return article

def save_article(article_data):
    existing_article = get_article_by_external_id(
        article_data["external_article_id"]
    )
    if existing_article is not None:
        return None

    tags = ",".join(article_data["tags"])

    published_at = None
    if article_data["published_at"]:
        published_at = datetime.fromisoformat(
            article_data["published_at"].replace("Z", "+00:00")
        )

    article = Article()
    article.external_article_id = article_data["external_article_id"]
    article.title = article_data["title"]
    article.description = article_data.get("description")
    article.url = article_data["url"]
    article.author_name = article_data["author_name"]
    article.tags = tags
    article.published_at = published_at
    article.cover_image_url = article_data.get("cover_image_url")

    try:
        db.session.add(article)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return article
