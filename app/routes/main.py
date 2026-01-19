"""Main routes - homepage and search"""
from flask import Blueprint, render_template, request
from app.models import Article, Category

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Homepage with search and recent articles"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    
    if query:
        # Full-text search will be implemented in feature/fts5-search
        articles = Article.query.filter(
            Article.title.ilike(f'%{query}%') |
            Article.content.ilike(f'%{query}%')
        ).paginate(page=page, per_page=20)
    else:
        articles = Article.query.order_by(
            Article.updated_at.desc()
        ).paginate(page=page, per_page=20)
    
    categories = Category.query.filter_by(parent_id=None).all()
    
    return render_template('index.html', 
                         articles=articles, 
                         categories=categories,
                         query=query)


@main_bp.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '')
    return render_template('search.html', query=query)
