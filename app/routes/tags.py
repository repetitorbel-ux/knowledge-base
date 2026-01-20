"""Tag routes"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Tag

tags_bp = Blueprint('tags', __name__)


@tags_bp.route('/manage')
@login_required
def manage():
    """Manage tags (admin only)"""
    if current_user.role != 'admin':
        flash('Доступ запрещен', 'error')
        return redirect(url_for('main.index'))
    
    tags = Tag.query.order_by(Tag.tag_type, Tag.name).all()
    return render_template('tags/manage.html', tags=tags)


@tags_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """Create new tag"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        tag = Tag(
            name=request.form['name'],
            tag_type=request.form.get('tag_type', 'primary'),
            color=request.form.get('color', 'secondary')
        )
        try:
            db.session.add(tag)
            db.session.commit()
            flash('Тег создан', 'success')
            return redirect(url_for('tags.manage'))
        except:
            db.session.rollback()
            flash('Ошибка: возможно, тег с таким именем уже существует', 'error')
    
    return render_template('tags/edit.html', tag=None)


@tags_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit tag"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    tag = Tag.query.get_or_404(id)
    
    if request.method == 'POST':
        tag.name = request.form['name']
        tag.tag_type = request.form.get('tag_type', 'primary')
        tag.color = request.form.get('color', 'secondary')
            
        try:
            db.session.commit()
            flash('Тег обновлен', 'success')
            return redirect(url_for('tags.manage'))
        except:
            db.session.rollback()
            flash('Ошибка при обновлении', 'error')
            
    return render_template('tags/edit.html', tag=tag)


@tags_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete tag"""
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    tag = Tag.query.get_or_404(id)
    db.session.delete(tag)
    db.session.commit()
    flash('Тег удален', 'success')
        
    return redirect(url_for('tags.manage'))
