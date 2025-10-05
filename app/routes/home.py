from flask import Blueprint, render_template, request
from flask_login import current_user
from ..models import Post, User, Comment, Like
from sqlalchemy.orm import joinedload
from datetime import datetime
from pytz import timezone

home_bp = Blueprint('home', __name__)
jakarta = timezone('Asia/Jakarta')


def convert_to_jakarta(post):
    """Utility untuk konversi waktu ke zona Asia/Jakarta."""
    if post.created_at:
        post.created_at = post.created_at.replace(tzinfo=timezone('UTC')).astimezone(jakarta)
    return post


def annotate_liked_status(posts):
    """Menandai apakah current_user sudah menyukai setiap post."""
    if not current_user.is_authenticated:
        for post in posts:
            post.liked = False
        return posts

    user_id = current_user.id
    for post in posts:
        post.liked = any(l.user_id == user_id for l in post.likes)
    return posts


@home_bp.route('/')
def home():
    posts = Post.query.options(
        joinedload(Post.comments).joinedload(Comment.user),
        joinedload(Post.likes)
    ).order_by(Post.created_at.desc()).limit(5).all()

    posts = annotate_liked_status(posts)
    posts = [convert_to_jakarta(post) for post in posts]

    return render_template(
        'home.html',
        posts=posts,
        current_user=current_user,
        users=User.query.all(),
        timestamp=datetime.now().timestamp()
    )


@home_bp.route('/search')
def search():
    query = request.args.get('q', '')
    posts_query = Post.query.options(
        joinedload(Post.comments).joinedload(Comment.user),
        joinedload(Post.likes)
    )

    if query:
        posts_query = posts_query.filter(Post.caption.ilike(f"%{query}%"))

    posts = posts_query.order_by(Post.created_at.desc()).all()
    posts = annotate_liked_status(posts)
    posts = [convert_to_jakarta(post) for post in posts]

    return render_template(
        'cards.html',
        posts=posts,
        current_user=current_user,
        timestamp=datetime.now().timestamp()
    )


@home_bp.route('/load_more_posts')
def load_more_posts():
    offset = int(request.args.get('offset', 0))
    limit = int(request.args.get('limit', 5))

    posts = Post.query.options(
        joinedload(Post.comments).joinedload(Comment.user),
        joinedload(Post.likes)
    ).order_by(Post.created_at.desc()).offset(offset).limit(limit).all()

    posts = annotate_liked_status(posts)
    posts = [convert_to_jakarta(post) for post in posts]

    return render_template(
        'cards.html',
        posts=posts,
        current_user=current_user,
        timestamp=datetime.now().timestamp()
    )
