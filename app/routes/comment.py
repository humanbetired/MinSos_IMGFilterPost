from flask import Blueprint, request, jsonify, url_for
from flask_login import login_required, current_user
from datetime import timezone as dt_timezone
from sqlalchemy.orm import joinedload
from pytz import timezone
from .. import db
from ..models import Comment, CommentLike, Post, Notification

comment_bp = Blueprint('comment', __name__)
jakarta = timezone('Asia/Jakarta')

def build_comment_tree(comments):
    comment_map = {c.id: c for c in comments}
    tree = []
    for c in comments:
        if c.parent_id:
            parent = comment_map.get(c.parent_id)
            if parent:
                if not hasattr(parent, 'replies_custom'):
                    parent.replies_custom = []
                parent.replies_custom.append(c)
        else:
            tree.append(c)
    return tree

@comment_bp.route('/comment/<int:post_id>', methods=['POST'])
@login_required
def ajax_comment(post_id):
    data = request.get_json()
    content = data.get('comment')
    parent_id = data.get('parent_id')

    if not content:
        return jsonify({'error': 'Komentar kosong'}), 400

    comment = Comment(
        content=content,
        user_id=current_user.id,
        post_id=post_id,
        parent_id=parent_id
    )
    db.session.add(comment)

    # 🔔 Buat notifikasi
    post = Post.query.get(post_id)
    if parent_id:
        parent_comment = Comment.query.get(parent_id)
        if parent_comment and parent_comment.user_id != current_user.id:
            notif = Notification(
                user_id=parent_comment.user_id,
                message=f"{current_user.username} membalas komentarmu.",
                url=url_for('home.home', _external=True) + f"?post_id={post_id}#comment-{comment.id}",
                is_read=False
            )
            db.session.add(notif)
    else:
        if post and post.user_id != current_user.id:
            notif = Notification(
                user_id=post.user_id,
                message=f"{current_user.username} mengomentari postinganmu.",
                url=url_for('home.home', _external=True) + f"?post_id={post_id}#comment-{comment.id}",
                is_read=False
            )
            db.session.add(notif)

    db.session.commit()
    return jsonify({
        'username': current_user.username,
        'content': comment.content
    })

@comment_bp.route('/get_comments/<int:post_id>')
def get_comments(post_id):
    comments = Comment.query.filter_by(post_id=post_id).options(
        joinedload(Comment.user),
        joinedload(Comment.likes),
    ).order_by(Comment.created_at).all()

    tree = build_comment_tree(comments)

    def serialize_comment(c, level=0):
        created_at = c.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=dt_timezone.utc)
        created_at = created_at.astimezone(jakarta)

        liked_by_user = any(l.user_id == current_user.id for l in c.likes) if current_user.is_authenticated else False

        return {
            'id': c.id,
            'username': c.user.username,
            'content': c.content,
            'created_at': created_at.strftime('%d %b %Y %H:%M'),
            'like_count': len(c.likes),
            'liked': liked_by_user,
            'can_delete': (current_user.is_authenticated and (current_user.id == c.user_id or current_user.is_admin)),
            'level': level,
            'replies': [serialize_comment(r, level + 1) for r in getattr(c, 'replies_custom', [])]
        }

    return jsonify({'comments': [serialize_comment(c) for c in tree]})

@comment_bp.route('/reply_comment/<int:parent_id>', methods=['POST'])
@login_required
def reply_comment(parent_id):
    parent_comment = Comment.query.get_or_404(parent_id)
    content = request.json.get('comment')
    if not content:
        return jsonify({'error': 'Komentar kosong'}), 400

    reply = Comment(
        content=content,
        user_id=current_user.id,
        post_id=parent_comment.post_id,
        parent_id=parent_id
    )
    db.session.add(reply)

    # 🔔 Notifikasi reply
    if parent_comment.user_id != current_user.id:
        notif = Notification(
            user_id=parent_comment.user_id,
            message=f"{current_user.username} membalas komentarmu.",
            url=url_for('home.home', _external=True) + f"?post_id={parent_comment.post_id}#comment-{reply.id}",
            is_read=False
        )
        db.session.add(notif)

    db.session.commit()
    return jsonify({
        'username': current_user.username,
        'content': reply.content,
        'created_at': reply.created_at.astimezone(jakarta).strftime('%d %b %Y %H:%M'),
        'comment_id': reply.id
    })

@comment_bp.route('/like_comment/<int:comment_id>', methods=['POST'])
@login_required
def like_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    like = CommentLike.query.filter_by(user_id=current_user.id, comment_id=comment_id).first()

    liked = False
    if like:
        db.session.delete(like)
    else:
        db.session.add(CommentLike(user_id=current_user.id, comment_id=comment_id))
        liked = True

        # 🔔 Notifikasi like komentar
        if comment.user_id != current_user.id:
            notif = Notification(
                user_id=comment.user_id,
                message=f"{current_user.username} menyukai komentarmu.",
                url=url_for('home.home', _external=True) + f"?post_id={comment.post_id}#comment-{comment.id}",
                is_read=False
            )
            db.session.add(notif)

    db.session.commit()
    count = CommentLike.query.filter_by(comment_id=comment_id).count()
    return jsonify({'likes': count, 'liked': liked})

@comment_bp.route('/delete_comment/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if current_user.id != comment.user_id and not current_user.is_admin:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'success': True})
