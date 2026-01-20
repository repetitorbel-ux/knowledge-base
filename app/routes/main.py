"""Main routes - homepage and search"""
from flask import Blueprint, render_template, request
from app.models import Article, Category

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Homepage with search and recent articles"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    
    # Fetch root categories for sidebar
    categories = Category.query.filter_by(parent_id=None).order_by(Category.sort_order).all()
    
    if query:
        # Full-text search using FTS5
        articles = Article.search(query, page=page)
    else:
        articles = Article.query.order_by(
            Article.updated_at.desc()
        ).paginate(page=page, per_page=10)
    
    return render_template('index.html', 
                         articles=articles, 
                         categories=categories,
                         query=query)


@main_bp.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '')
    return render_template('search.html', query=query)
