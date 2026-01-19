"""Article routes - CRUD operations"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Article, Category, Tag

articles_bp = Blueprint('articles', __name__)


@articles_bp.route('/<int:id>')
def view(id):
    """View single article"""
    article = Article.query.get_or_404(id)
    return render_template('articles/view.html', article=article)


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
        db.session.add(article)
        db.session.commit()
        flash('Статья создана', 'success')
        return redirect(url_for('articles.view', id=article.id))
    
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
