from models.article import Article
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