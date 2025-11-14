from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/list', methods=['GET'])
@login_required
def list_notifications():
    """Get all notifications for current user"""
    from app import Notification
    
    limit = request.args.get('limit', 20, type=int)
    unread_only = request.args.get('unread_only', 'false').lower() == 'true'
    
    query = Notification.query.filter_by(user_id=current_user.id)
    
    if unread_only:
        query = query.filter_by(is_read=False)
    
    notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()
    
    return jsonify({
        'notifications': [n.to_dict() for n in notifications],
        'unread_count': Notification.query.filter_by(
            user_id=current_user.id, 
            is_read=False
        ).count()
    }), 200

@notifications_bp.route('/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_read(notif_id):
    """Mark notification as read"""
    from app import db, Notification
    
    notification = Notification.query.get(notif_id)
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    if notification.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    notification.is_read = True
    db.session.commit()
    
    return jsonify({'message': 'Marked as read'}), 200

@notifications_bp.route('/mark_all_read', methods=['POST'])
@login_required
def mark_all_read():
    """Mark all notifications as read"""
    from app import db, Notification
    
    Notification.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).update({'is_read': True})
    
    db.session.commit()
    
    return jsonify({'message': 'All notifications marked as read'}), 200

@notifications_bp.route('/<int:notif_id>', methods=['DELETE'])
@login_required
def delete_notification(notif_id):
    """Delete a notification"""
    from app import db, Notification
    
    notification = Notification.query.get(notif_id)
    
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    
    if notification.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(notification)
    db.session.commit()
    
    return jsonify({'message': 'Notification deleted'}), 200

@notifications_bp.route('/clear_old', methods=['POST'])
@login_required
def clear_old():
    """Clear notifications older than 30 days"""
    from app import db, Notification
    
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    old_notifs = Notification.query.filter(
        Notification.user_id == current_user.id,
        Notification.created_at < thirty_days_ago
    ).all()
    
    count = len(old_notifs)
    
    for notif in old_notifs:
        db.session.delete(notif)
    
    db.session.commit()
    
    return jsonify({
        'message': f'Cleared {count} old notifications'
    }), 200

@notifications_bp.route('/unread_count', methods=['GET'])
@login_required
def unread_count():
    """Get count of unread notifications"""
    from app import Notification
    
    count = Notification.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).count()
    
    return jsonify({'count': count}), 200

@notifications_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def notification_settings():
    """Get/Update notification preferences"""
    from app import db
    
    if request.method == 'POST':
        data = request.get_json()
        
        # Update user notification preferences
        # You can add a preferences JSON field to User model
        # For now, we'll just return success
        
        return jsonify({'message': 'Settings updated'}), 200
    
    # Return current settings
    settings = {
        'messages': True,
        'friend_requests': True,
        'mentions': True,
        'reactions': True,
        'polls': True,
        'group_invites': True
    }
    
    return jsonify(settings), 200

# Helper functions to create notifications
def notify_new_message(user_id, sender_name, message_preview):
    """Create notification for new message"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='message',
        title=f'New message from {sender_name}',
        content=message_preview[:100],
        link='/chat'
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def notify_friend_request(user_id, sender_name):
    """Create notification for friend request"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='friend_request',
        title='New friend request',
        content=f'{sender_name} sent you a friend request',
        link='/friends/requests'
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def notify_friend_accepted(user_id, accepter_name):
    """Create notification for accepted friend request"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='friend_accepted',
        title='Friend request accepted',
        content=f'{accepter_name} accepted your friend request',
        link='/friends'
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def notify_group_invite(user_id, group_name, inviter_name):
    """Create notification for group invitation"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='group_invite',
        title='Group invitation',
        content=f'{inviter_name} invited you to {group_name}',
        link='/groups'
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def notify_mention(user_id, mentioner_name, context):
    """Create notification for @mention"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='mention',
        title=f'{mentioner_name} mentioned you',
        content=context[:100],
        link='/chat'
    )
    db.session.add(notif)
    db.session.commit()
    return notif

def notify_reaction(user_id, reactor_name, emoji):
    """Create notification for message reaction"""
    from app import db, Notification
    
    notif = Notification.create_notification(
        user_id=user_id,
        type='reaction',
        title='New reaction',
        content=f'{reactor_name} reacted with {emoji}',
        link='/chat'
    )
    db.session.add(notif)
    db.session.commit()
    return notif