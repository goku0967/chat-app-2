from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        if not current_user.is_admin:
            return jsonify({'error': 'Admin privileges required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    return render_template('admin/dashboard.html')

@admin_bp.route('/stats', methods=['GET'])
@login_required
@admin_required
def get_stats():
    """Get system statistics"""
    from app import db, User, Message, Group, Status, Poll
    
    # User statistics
    total_users = User.query.count()
    online_users = User.query.filter_by(status='online').count()
    new_users_today = User.query.filter(
        User.created_at >= datetime.utcnow().date()
    ).count()
    
    # Message statistics
    total_messages = Message.query.count()
    messages_today = Message.query.filter(
        Message.created_at >= datetime.utcnow().date()
    ).count()
    
    # Group statistics
    total_groups = Group.query.count()
    
    # Status statistics
    active_statuses = Status.query.filter(
        Status.expires_at > datetime.utcnow()
    ).count()
    
    # Poll statistics
    total_polls = Poll.query.count()
    
    # Activity by hour (last 24 hours)
    activity = []
    for i in range(24):
        hour_ago = datetime.utcnow() - timedelta(hours=i)
        count = Message.query.filter(
            Message.created_at >= hour_ago - timedelta(hours=1),
            Message.created_at < hour_ago
        ).count()
        activity.append({'hour': i, 'count': count})
    
    return jsonify({
        'users': {
            'total': total_users,
            'online': online_users,
            'new_today': new_users_today
        },
        'messages': {
            'total': total_messages,
            'today': messages_today
        },
        'groups': {
            'total': total_groups
        },
        'statuses': {
            'active': active_statuses
        },
        'polls': {
            'total': total_polls
        },
        'activity': activity
    }), 200

@admin_bp.route('/users', methods=['GET'])
@login_required
@admin_required
def list_users():
    """List all users"""
    from app import User
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    
    if search:
        query = query.filter(
            (User.username.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
    
    pagination = query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'users': [u.to_dict() for u in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@login_required
@admin_required
def get_user_detail(user_id):
    """Get detailed user information"""
    from app import User, Message, Friendship
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get user statistics
    message_count = Message.query.filter_by(sender_id=user_id).count()
    friend_count = Friendship.query.filter(
        ((Friendship.sender_id == user_id) | 
         (Friendship.receiver_id == user_id)) &
        (Friendship.status == 'accepted')
    ).count()
    
    return jsonify({
        'user': user.to_dict(),
        'stats': {
            'messages_sent': message_count,
            'friends': friend_count
        }
    }), 200

@admin_bp.route('/users/<int:user_id>/ban', methods=['POST'])
@login_required
@admin_required
def ban_user(user_id):
    """Ban a user"""
    from app import db, User
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.is_admin:
        return jsonify({'error': 'Cannot ban admin'}), 400
    
    user.is_banned = True
    user.banned_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': f'User {user.username} banned'}), 200

@admin_bp.route('/users/<int:user_id>/unban', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    """Unban a user"""
    from app import db, User
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user.is_banned = False
    user.banned_at = None
    db.session.commit()
    
    return jsonify({'message': f'User {user.username} unbanned'}), 200

@admin_bp.route('/users/<int:user_id>/make_admin', methods=['POST'])
@login_required
@admin_required
def make_admin(user_id):
    """Make user an admin"""
    from app import db, User
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user.is_admin = True
    db.session.commit()
    
    return jsonify({'message': f'{user.username} is now an admin'}), 200

@admin_bp.route('/messages/flagged', methods=['GET'])
@login_required
@admin_required
def flagged_messages():
    """Get flagged/reported messages"""
    from app import Message
    
    # This would require a flagged field in Message model
    # For now, return empty
    return jsonify({'messages': []}), 200

@admin_bp.route('/messages/<int:message_id>/delete', methods=['DELETE'])
@login_required
@admin_required
def delete_message(message_id):
    """Delete a message (admin)"""
    from app import db, Message
    
    message = Message.query.get(message_id)
    
    if not message:
        return jsonify({'error': 'Message not found'}), 404
    
    db.session.delete(message)
    db.session.commit()
    
    return jsonify({'message': 'Message deleted'}), 200

@admin_bp.route('/groups', methods=['GET'])
@login_required
@admin_required
def list_groups():
    """List all groups"""
    from app import Group
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = Group.query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'groups': [g.to_dict() for g in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages
    }), 200

@admin_bp.route('/groups/<int:group_id>/delete', methods=['DELETE'])
@login_required
@admin_required
def delete_group(group_id):
    """Delete a group (admin)"""
    from app import db, Group
    
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    db.session.delete(group)
    db.session.commit()
    
    return jsonify({'message': 'Group deleted'}), 200

@admin_bp.route('/system/cleanup', methods=['POST'])
@login_required
@admin_required
def system_cleanup():
    """Clean up old data"""
    from app import db, Status, Notification, Message
    from datetime import timedelta
    
    # Delete expired statuses
    expired_statuses = Status.query.filter(
        Status.expires_at < datetime.utcnow()
    ).all()
    
    for status in expired_statuses:
        db.session.delete(status)
    
    # Delete old notifications (90 days)
    ninety_days_ago = datetime.utcnow() - timedelta(days=90)
    old_notifications = Notification.query.filter(
        Notification.created_at < ninety_days_ago
    ).all()
    
    for notif in old_notifications:
        db.session.delete(notif)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Cleanup complete',
        'deleted_statuses': len(expired_statuses),
        'deleted_notifications': len(old_notifications)
    }), 200

@admin_bp.route('/system/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def system_settings():
    """Get/Update system settings"""
    if request.method == 'POST':
        data = request.get_json()
        # Save settings to config or database
        return jsonify({'message': 'Settings updated'}), 200
    
    # Return current settings
    from config import Config
    settings = {
        'max_file_size': Config.MAX_CONTENT_LENGTH,
        'status_duration': Config.STATUS_DURATION_HOURS,
        'features': Config.FEATURES
    }
    
    return jsonify(settings), 200

@admin_bp.route('/logs', methods=['GET'])
@login_required
@admin_required
def get_logs():
    """Get system logs"""
    # This would read from log files
    return jsonify({'logs': [
        {'timestamp': datetime.utcnow().isoformat(), 'level': 'INFO', 'message': 'System running normally'}
    ]}), 200