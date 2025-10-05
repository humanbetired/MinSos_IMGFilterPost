from flask import Blueprint, render_template, redirect, url_for, jsonify
from flask_login import login_required, current_user
from ..models import Notification, db
from pytz import timezone, utc


notification_bp = Blueprint('notification', __name__, url_prefix='/notifikasi')
jakarta = timezone('Asia/Jakarta')


@notification_bp.route('/notifikasi')
@login_required
def view_notifications():
    jakarta = timezone('Asia/Jakarta')
    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()

    for n in notifs:
        if n.created_at.tzinfo is None:
            n.created_at = n.created_at.replace(tzinfo=timezone('UTC'))
        n.created_at = n.created_at.astimezone(jakarta)

    return render_template('notification.html', notifs=notifs)



@notification_bp.route('/api/mark_read', methods=['POST'])
@login_required
def mark_read_api():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return jsonify({'success': True})



@notification_bp.route('/api/notifications')
@login_required
def api_notifications():
    jakarta = timezone('Asia/Jakarta')

    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()

    return jsonify([
        {
            'id': n.id,
            'message': n.message,
            'created_at': (
                n.created_at.replace(tzinfo=utc).astimezone(jakarta).strftime('%d %b %Y %H:%M')
                if n.created_at.tzinfo is None else
                n.created_at.astimezone(jakarta).strftime('%d %b %Y %H:%M')
            ),
            'is_read': n.is_read,
            'url': n.url or "#"
        }
        for n in notifs
    ])



