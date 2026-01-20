"""Script to clear all articles from the database"""
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import Article

def clear_articles():
    app = create_app('development')
    
    with app.app_context():
        # Count existing articles
        count = Article.query.count()
        if count == 0:
            print("No articles found in database.")
            return

        confirm = input(f"Found {count} articles. Are you sure you want to DELETE ALL of them? (y/n): ")
        if confirm.lower() != 'y':
            print("Operation cancelled.")
            return

        print("Deleting all articles...")
        try:
            # Delete in bulk
            num_deleted = Article.query.delete()
            db.session.commit()
            print(f"Successfully deleted {num_deleted} articles.")
        except Exception as e:
            db.session.rollback()
            print(f"Error occurred: {e}")

if __name__ == '__main__':
    clear_articles()
