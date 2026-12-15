from models.article import Article
from extensions import db
from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError

def get_articles(
    title="",
    author="",
    tags="",
    published_from="",
    published_to="",
    read_status="",
    favorite_status=""
):
    statement = db.select(Article)

    if title:
        statement = statement.where(
            Article.title.like(f"%{title}%")
        )

    if author:
        statement = statement.where(
            Article.author_name.like(f"%{author}%")
        )

    if tags:
        statement = statement.where(
            Article.tags.like(f"%{tags}%")
        )

    if published_from:
        from_date = datetime.strptime(published_from, "%Y-%m-%d")
        statement = statement.where(
            Article.published_at >= from_date
        )

    if published_to:
        to_date = datetime.strptime(published_to, "%Y-%m-%d") + timedelta(days=1)
        statement = statement.where(
            Article.published_at < to_date
        )

    if read_status == "unread":
        statement = statement.where(Article.is_read.is_(False))

    if read_status == "read":
        statement = statement.where(Article.is_read.is_(True))

    if favorite_status == "favorite":
        statement = statement.where(Article.is_favorite.is_(True))

    statement = statement.order_by(
        Article.saved_at.desc(),
        Article.id.desc()
    )

    return db.session.execute(statement).scalars().all()

def get_article_by_id(article_id):
    return db.session.get(Article, article_id)

def get_article_by_external_id(external_article_id):
    statement = db.select(Article).where(
        Article.external_article_id == external_article_id
    )

    return db.session.execute(statement).scalar_one_or_none()

def get_saved_external_ids(external_article_ids):
    if not external_article_ids:
        return set()

    statement = db.select(Article.external_article_id).where(
        Article.external_article_id.in_(external_article_ids)
    )

    return set(
        db.session.execute(statement).scalars().all()
    )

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

        if published_at.tzinfo is None:
            published_at = published_at.replace(tzinfo=timezone.utc)

        published_at = published_at.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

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

    except IntegrityError:
        db.session.rollback()

        existing_article = get_article_by_external_id(
            article_data["external_article_id"]
        )

        if existing_article is not None:
            return None

        raise

    except Exception:
        db.session.rollback()
        raise

    return article