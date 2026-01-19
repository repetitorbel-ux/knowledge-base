"""SQLAlchemy Database Models"""
from datetime import datetime
from flask_login import UserMixin
from app import db, login_manager

# Association table for Article-Tag many-to-many relationship
article_tags = db.Table('article_tags',
    db.Column('article_id', db.Integer, db.ForeignKey('articles.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)

# Association table for Article relations (many-to-many self-referential)
article_relations = db.Table('article_relations',
    db.Column('source_id', db.Integer, db.ForeignKey('articles.id'), primary_key=True),
    db.Column('target_id', db.Integer, db.ForeignKey('articles.id'), primary_key=True),
    db.Column('relation_type', db.String(50))  # related, solution, duplicate
)

class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    
    # Relationships
    articles = db.relationship('Article', backref='author', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Category(db.Model):
    """Category model with hierarchical structure"""
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, index=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    icon = db.Column(db.String(10), default='📁')
    sort_order = db.Column(db.Integer, default=0)
    
    # Relationships
    children = db.relationship('Category', 
                             backref=db.backref('parent', remote_side=[id]),
                             lazy='dynamic')
    articles = db.relationship('Article', backref='category', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'


class Tag(db.Model):
    """Tag model for flexible classification"""
    __tablename__ = 'tags'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, index=True)
    tag_type = db.Column(db.String(20))  # system, area, type, status
    color = db.Column(db.String(20), default='secondary')

    def __repr__(self):
        return f'<Tag {self.name}>'


class Article(db.Model):
    """Main knowledge base article model"""
    __tablename__ = 'articles'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(256), index=True)
    short_desc = db.Column(db.String(512))
    content = db.Column(db.Text)
    solution = db.Column(db.Text)
    
    # Foreign Keys
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tags = db.relationship('Tag', secondary=article_tags, 
                         backref=db.backref('articles', lazy='dynamic'))
    
    related_articles = db.relationship(
        'Article',
        secondary=article_relations,
        primaryjoin=(article_relations.c.source_id == id),
        secondaryjoin=(article_relations.c.target_id == id),
        backref=db.backref('referenced_by', lazy='dynamic'),
        lazy='dynamic'
    )

    def __repr__(self):
        return f'<Article {self.title}>'

    @classmethod
    def search(cls, query, page=1, per_page=20):
        """Full-text search using FTS5"""
        if not query:
            return cls.query.order_by(cls.updated_at.desc()).paginate(page=page, per_page=per_page)
            
        # Search query execution
        # We join with the original table to get full objects
        return cls.query.join(
            db.aliased(cls, name='fts_q'),
            cls.id == db.text("articles_fts.rowid")
        ).filter(
            db.text("articles_fts MATCH :query")
        ).params(query=f"{query}*").paginate(page=page, per_page=per_page)

# FTS5 Setup triggers
from sqlalchemy import event, DDL

# Trigger to create virtual table after Article table is created
create_fts_table = DDL("""
    CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
        title, short_desc, content, solution,
        content='articles', content_rowid='id'
    );
""")

# Triggers to keep FTS index updated
trigger_insert = DDL("""
    CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
        INSERT INTO articles_fts(rowid, title, short_desc, content, solution) 
        VALUES (new.id, new.title, new.short_desc, new.content, new.solution);
    END;
""")

trigger_delete = DDL("""
    CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON articles BEGIN
        INSERT INTO articles_fts(articles_fts, rowid, title, short_desc, content, solution) 
        VALUES('delete', old.id, old.title, old.short_desc, old.content, old.solution);
    END;
""")

trigger_update = DDL("""
    CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON articles BEGIN
        INSERT INTO articles_fts(articles_fts, rowid, title, short_desc, content, solution) 
        VALUES('delete', old.id, old.title, old.short_desc, old.content, old.solution);
        INSERT INTO articles_fts(rowid, title, short_desc, content, solution) 
        VALUES (new.id, new.title, new.short_desc, new.content, new.solution);
    END;
""")

event.listen(Article.__table__, 'after_create', create_fts_table)
event.listen(Article.__table__, 'after_create', trigger_insert)
event.listen(Article.__table__, 'after_create', trigger_delete)
event.listen(Article.__table__, 'after_create', trigger_update)
