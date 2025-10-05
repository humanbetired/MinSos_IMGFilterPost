from . import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    posts = db.relationship('Post', backref='user', lazy=True, cascade='all, delete')
    comments = db.relationship('Comment', backref='user', lazy=True, cascade='all, delete')
    likes = db.relationship('Like', backref='user', lazy=True, cascade='all, delete')
    comment_likes = db.relationship('CommentLike', backref='user', lazy=True, cascade='all, delete')


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image = db.Column(db.String(300), nullable=False)
    caption = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', name='fk_post_user'), nullable=False)

    comments = db.relationship('Comment', backref='post', lazy=True, cascade="all, delete")
    likes = db.relationship('Like', backref='post', lazy=True, cascade="all, delete")

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'))
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)

    replies = db.relationship('Comment',
                              backref=db.backref('parent', remote_side=[id]),
                              cascade="all, delete")
    likes = db.relationship('CommentLike', backref='comment', lazy=True, cascade="all, delete")  # ← tambahkan ini



class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', name='fk_like_user'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id', name='fk_like_post'), nullable=False)

class CommentLike(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', name='fk_commentlike_user'), nullable=False)
    comment_id = db.Column(db.Integer, db.ForeignKey('comment.id', name='fk_commentlike_comment'), nullable=False)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    url = db.Column(db.String(300))  # ⬅️ Tambahkan kolom url

    user = db.relationship("User", backref="notifications")

