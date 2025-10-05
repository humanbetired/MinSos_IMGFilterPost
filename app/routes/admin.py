from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import User, Post, Notification
from .. import db
import os

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@login_required
def dashboard():
    if not current_user.is_admin:
        flash("Hanya admin yang dapat mengakses halaman ini.", "error")
        return redirect(url_for('home.home'))

    users = User.query.filter_by(is_admin=False).all()
    return render_template('admin_dashboard.html', users=users)


@admin_bp.route('/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        flash("Akses ditolak.", "error")
        return redirect(url_for('home.home'))

    user = User.query.get_or_404(user_id)

    for post in user.posts:
        image_path = os.path.join('app', 'static', 'uploads', post.image)
        if os.path.exists(image_path):
            os.remove(image_path)

    db.session.delete(user)
    db.session.commit()
    flash("User dan semua datanya berhasil dihapus.", "success")
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/delete_post/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    if not current_user.is_admin:
        flash("Akses ditolak.", "error")
        return redirect(url_for('home.home'))

    post = Post.query.get_or_404(post_id)
    user_id = post.user_id 

    image_path = os.path.join('static', 'uploads', post.image)
    if os.path.exists(image_path):
        os.remove(image_path)

    db.session.delete(post)

    notif = Notification(
        user_id=user_id,
        message=f"Postinganmu telah dihapus oleh admin."
    )
    db.session.add(notif)

    db.session.commit()
    flash("Postingan berhasil dihapus oleh admin.", "success")
    return redirect(url_for('home.home'))
