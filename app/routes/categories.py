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
        flash('Недостаточно прав', 'error')
        return redirect(url_for('main.index'))
    
    categories = Category.query.filter_by(parent_id=None).all()
    return render_template('categories/manage.html', categories=categories)


@categories_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """Create new category"""
    if current_user.role != 'admin':
        flash('Недостаточно прав', 'error')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        category = Category(
            name=request.form['name'],
            parent_id=request.form.get('parent_id') or None,
            icon=request.form.get('icon', '📁')
        )
        db.session.add(category)
        db.session.commit()
        flash('Категория создана', 'success')
        return redirect(url_for('categories.manage'))
    
    parent_categories = Category.query.filter_by(parent_id=None).all()
    return render_template('categories/edit.html', 
                         category=None, 
                         parent_categories=parent_categories)
