"""Initialize database with admin user and basic data"""
import sys
import os
from werkzeug.security import generate_password_hash

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Category, Tag

def init_db():
    app = create_app('development')
    
    with app.app_context():
        # Create tables (if not exist)
        db.create_all()
        
        # Create admin user
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("Creating admin user...")
            admin = User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin)
        else:
            print("Admin user already exists.")
            
        # Create root categories
        categories = ['Общее', 'Команды', 'Сеть', 'ЭЦП', 'ПО']
        for cat_name in categories:
            if not Category.query.filter_by(name=cat_name).first():
                print(f"Creating category: {cat_name}")
                cat = Category(name=cat_name)
                db.session.add(cat)

        # Create basic tags
        tags = [
            ('Ошибка', 'type', 'danger'),
            ('Инструкция', 'type', 'success'),
            ('Настройка', 'type', 'info'),
            ('Oracle', 'system', 'primary'),
            ('ЭЦП', 'area', 'warning')
        ]
        
        for name, type_, color in tags:
            if not Tag.query.filter_by(name=name).first():
                print(f"Creating tag: {name}")
                tag = Tag(name=name, tag_type=type_, color=color)
                db.session.add(tag)

        db.session.commit()
        print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()
