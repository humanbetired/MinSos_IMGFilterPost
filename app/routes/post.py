from flask import Blueprint, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from ..models import Post, Like, Notification
from .. import db
from ..cnn_model import is_gambling_ad
import os, hashlib, time

post_bp = Blueprint('post', __name__, url_prefix='/post')


@post_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    caption = request.form.get('caption', '').strip()
    file = request.files.get('image')

    # Validasi caption maksimal 100 kata
    if len(caption.split()) > 100:
        flash('Caption tidak boleh lebih dari 100 kata.', 'error')
        return redirect(url_for('home.home'))

    if not file:
        flash('Tidak ada file gambar yang dipilih.', 'error')
        return redirect(url_for('home.home'))

    # Proses penamaan dan penyimpanan file
    ext = os.path.splitext(file.filename)[1]
    hashed_name = hashlib.md5((file.filename + str(time.time())).encode()).hexdigest()
    filename = f"{hashed_name}{ext}"

    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    # Cek konten gambar
    label, probability, _, analysis_time = is_gambling_ad(filepath)

    if label == "Judol":
        os.remove(filepath)
        flash(f'Gambar ditolak karena terdeteksi sebagai iklan judi (Probabilitas: {probability:.2f}).', 'error')
        return redirect(url_for('home.home'))

    # Simpan ke database
    post = Post(image=filename, caption=caption, user_id=current_user.id)
    db.session.add(post)
    db.session.commit()

    flash(f'Berhasil upload (Probabilitas bukan judi: {probability:.2f}, waktu: {analysis_time:.3f}s).', 'success')
    return redirect(url_for('home.home'))


@post_bp.route('/like/<int:post_id>', methods=['POST'])
@login_required
def like_post(post_id):
    post = Post.query.get_or_404(post_id)

    if post.user_id == current_user.id:
        return jsonify({'likes': len(post.likes), 'liked': False})  # Tidak beri notifikasi untuk self-like

    existing_like = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()

    liked = False
    if existing_like:
        db.session.delete(existing_like)
    else:
        db.session.add(Like(user_id=current_user.id, post_id=post_id))
        liked = True

        # Notifikasi untuk like postingan orang lain
        notif = Notification(
            user_id=post.user_id,
            message=f"{current_user.username} menyukai postinganmu.",
            url=url_for('home.home', _anchor=f'post-{post_id}', _external=True),
            is_read=False
        )
        db.session.add(notif)

    db.session.commit()
    count = Like.query.filter_by(post_id=post_id).count()
    return jsonify({'likes': count, 'liked': liked})


@post_bp.route('/update_caption', methods=['POST'])
@login_required
def update_caption():
    post_id = request.form.get('post_id')
    new_caption = request.form.get('caption', '').strip()

    # Validasi jumlah kata
    if len(new_caption.split()) > 100:
        flash('Caption maksimal 100 kata.', 'error')
        return redirect(request.referrer)

    post = Post.query.get_or_404(post_id)

    if post.user_id != current_user.id and not current_user.is_admin:
        flash('Anda tidak memiliki izin mengedit caption ini.', 'error')
        return redirect(request.referrer)

    post.caption = new_caption
    db.session.commit()
    flash('Caption berhasil diperbarui.', 'success')
    return redirect(request.referrer)


@post_bp.route('/delete_post/<int:post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)

    if post.user_id != current_user.id:
        flash("Kamu tidak punya izin menghapus postingan ini.", "error")
        return redirect(url_for('home.home'))

    image_path = os.path.join('static/uploads', post.image)
    if os.path.exists(image_path):
        os.remove(image_path)

    db.session.delete(post)
    db.session.commit()
    flash("Postingan berhasil dihapus.", "success")
    return redirect(url_for('home.home'))
