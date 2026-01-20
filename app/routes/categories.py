"""Category routes"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Category, Article

categories_bp = Blueprint('categories', __name__)


@categories_bp.route('/<int:id>')
def view(id):
    """View category with its articles"""
    category = Category.query.get_or_404(id)
    page = request.args.get('page', 1, type=int)
    
    articles = Article.query.filter_by(
        category_id=id
    ).order_by(Article.updated_at.desc()).paginate(page=page, per_page=20)
    
    subcategories = Category.query.filter_by(parent_id=id).all()
    
    return render_template('categories/view.html', 
                         category=category,
                         articles=articles,
                         subcategories=subcategories)


@categories_bp.route('/manage')
@login_required
def manage():
    """Manage categories (admin only)"""
    if current_user.role != 'admin':
        flash('Доступ запрещен', 'error')
        return redirect(url_for('main.index'))
    
    categories = Category.query.order_by(Category.name).all()
    return render_template('categories/manage.html', categories=categories)


@categories_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """Create new category"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        category = Category(
            name=request.form['name'],
            icon=request.form.get('icon', '📁'),
            parent_id=request.form.get('parent_id') or None
        )
        try:
            db.session.add(category)
            db.session.commit()
            flash('Категория создана', 'success')
            return redirect(url_for('categories.manage'))
        except:
            db.session.rollback()
            flash('Ошибка: возможно, категория с таким именем уже существует', 'error')
    
    # Fetch categories for parent selection
    categories = Category.query.order_by(Category.name).all()
    return render_template('categories/edit.html', category=None, categories=categories)


@categories_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit category"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        category.name = request.form['name']
        category.icon = request.form.get('icon', '📁')
        
        # Prevent setting self as parent
        parent_id = request.form.get('parent_id')
        if parent_id and int(parent_id) != category.id:
            category.parent_id = parent_id
        else:
            category.parent_id = None
            
        try:
            db.session.commit()
            flash('Категория обновлена', 'success')
            return redirect(url_for('categories.manage'))
        except:
            db.session.rollback()
            flash('Ошибка при обновлении', 'error')
            
    categories = Category.query.filter(Category.id != id).order_by(Category.name).all()
    return render_template('categories/edit.html', category=category, categories=categories)


@categories_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete category"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    category = Category.query.get_or_404(id)
    
    # Check if category has children or articles
    if category.children.count() > 0 or category.articles.count() > 0:
        flash('Нельзя удалить категорию, в которой есть подкатегории или статьи', 'error')
    else:
        db.session.delete(category)
        db.session.commit()
        flash('Категория удалена', 'success')
        
    return redirect(url_for('categories.manage'))
