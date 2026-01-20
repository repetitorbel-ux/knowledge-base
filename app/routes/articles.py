"""Article routes - CRUD operations"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
import markdown
import bleach
from app import db
from app.models import Article, Category, Tag

articles_bp = Blueprint('articles', __name__)


@articles_bp.route('/<int:id>')
def view(id):
    """View single article"""
    article = Article.query.get_or_404(id)
    
    # Render Markdown
    md_extensions = ['fenced_code', 'tables', 'nl2br']
    
    content_html = None
    if article.content:
        # Allow specific tags and attributes for safety
        allowed_tags = bleach.sanitizer.ALLOWED_TAGS + [
            'p', 'br', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
            'table', 'thead', 'tbody', 'tr', 'th', 'td',
            'pre', 'code', 'img', 'blockquote', 'ul', 'ol', 'li', 'hr'
        ]
        allowed_attrs = {
            '*': ['class', 'id'],
            'img': ['src', 'alt', 'title'],
            'a': ['href', 'title', 'target']
        }
        
        raw_html = markdown.markdown(article.content, extensions=md_extensions)
        content_html = bleach.clean(raw_html, tags=allowed_tags, attributes=allowed_attrs)

    solution_html = None
    if article.solution:
        raw_solution = markdown.markdown(article.solution, extensions=md_extensions)
        solution_html = bleach.clean(raw_solution, tags=allowed_tags, attributes=allowed_attrs)
    
    return render_template('articles/view.html', 
                         article=article,
                         content_html=content_html,
                         solution_html=solution_html)


@articles_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """Create new article (admin only)"""
    if current_user.role != 'admin':
        flash('Недостаточно прав для создания статьи', 'error')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        article = Article(
            title=request.form['title'],
            short_desc=request.form.get('short_desc', ''),
            content=request.form.get('content', ''),
            solution=request.form.get('solution', ''),
            category_id=request.form.get('category_id'),
            author_id=current_user.id
        )
        
        # Handle tags
        tag_ids = request.form.getlist('tags')
        if tag_ids:
            article.tags = Tag.query.filter(Tag.id.in_(tag_ids)).all()
            
        db.session.add(article)
        db.session.commit()
        flash('Статья создана', 'success')
        return redirect(url_for('articles.view', id=article.id))
    
    categories = Category.query.filter_by(parent_id=None).all() # Better to fetch hierarchy if possible or linear list
    # For dropdown we might want all categories, maybe sorted
    categories = Category.query.all()
    tags = Tag.query.all()
    return render_template('articles/edit.html', 
                         article=None, 
                         categories=categories,
                         tags=tags)


@articles_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit existing article (admin only)"""
    if current_user.role != 'admin':
        flash('Недостаточно прав для редактирования', 'error')
        return redirect(url_for('articles.view', id=id))
    
    article = Article.query.get_or_404(id)
    
    if request.method == 'POST':
        article.title = request.form['title']
        article.short_desc = request.form.get('short_desc', '')
        article.content = request.form.get('content', '')
        article.solution = request.form.get('solution', '')
        article.category_id = request.form.get('category_id')
        
        # Handle tags
        tag_ids = request.form.getlist('tags')
        article.tags = Tag.query.filter(Tag.id.in_(tag_ids)).all()
        
        db.session.commit()
        flash('Статья обновлена', 'success')
        return redirect(url_for('articles.view', id=article.id))
    
    categories = Category.query.all()
    tags = Tag.query.all()
    return render_template('articles/edit.html', 
                         article=article, 
                         categories=categories,
                         tags=tags)


@articles_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete article (admin only)"""
    if current_user.role != 'admin':
        flash('Недостаточно прав для удаления', 'error')
        return redirect(url_for('articles.view', id=id))
    
    article = Article.query.get_or_404(id)
    db.session.delete(article)
    db.session.commit()
    flash('Статья удалена', 'success')
    return redirect(url_for('main.index'))
