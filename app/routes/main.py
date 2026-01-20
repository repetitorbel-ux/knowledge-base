"""Main routes - homepage and search"""
from flask import Blueprint, render_template, request
from app.models import Article, Category, Tag

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Homepage with search, categories, and tags"""
    query = request.args.get('q', '')
    tag_name = request.args.get('tag', '')
    page = request.args.get('page', 1, type=int)
    
    # Fetch root categories for sidebar
    categories = Category.query.filter_by(parent_id=None).order_by(Category.sort_order).all()
    # Fetch all tags for sidebar (grouped by type would be nice, but simple list for now)
    tags = Tag.query.order_by(Tag.name).all()
    
    if query:
        # Full-text search using FTS5
        articles = Article.search(query, page=page)
    elif tag_name:
        # Filter by tag
        tag = Tag.query.filter_by(name=tag_name).first_or_404()
        articles = Article.query.filter(Article.tags.contains(tag)).order_by(
            Article.updated_at.desc()
        ).paginate(page=page, per_page=10)
    else:
        articles = Article.query.order_by(
            Article.updated_at.desc()
        ).paginate(page=page, per_page=10)
    
    return render_template('index.html', 
                         articles=articles, 
                         categories=categories,
                         tags=tags,
                         query=query,
                         current_tag=tag_name)


@main_bp.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '')
    return render_template('search.html', query=query)
