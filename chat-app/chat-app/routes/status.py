from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime

status_bp = Blueprint('status', __name__)

@status_bp.route('/create', methods=['POST'])
@login_required
def create_status():
    """Create a new status update"""
    from app import db, Status
    
    data = request.get_json()
    
    content = data.get('content', '')
    media_url = data.get('media_url')
    media_type = data.get('media_type', 'text')
    background_color = data.get('background_color', '#7289da')
    font_style = data.get('font_style', 'normal')
    
    if not content and not media_url:
        return jsonify({'error': 'Content or media required'}), 400
    
    status = Status(
        user_id=current_user.id,
        content=content,
        media_url=media_url,
        media_type=media_type,
        background_color=background_color,
        font_style=font_style
    )
    
    db.session.add(status)
    db.session.commit()
    
    return jsonify({
        'message': 'Status created',
        'status': status.to_dict()
    }), 201

@status_bp.route('/my', methods=['GET'])
@login_required
def my_status():
    """Get current user's active status updates"""
    from app import Status
    
    statuses = Status.query.filter_by(user_id=current_user.id)\
        .filter(Status.expires_at > datetime.utcnow())\
        .order_by(Status.created_at.desc())\
        .all()
    
    return jsonify({
        'statuses': [s.to_dict() for s in statuses]
    }), 200

@status_bp.route('/friends', methods=['GET'])
@login_required
def friends_status():
    """Get status updates from friends"""
    from app import Status, Friendship
    
    # Get friend IDs
    friendships = Friendship.query.filter(
        ((Friendship.sender_id == current_user.id) | 
         (Friendship.receiver_id == current_user.id)) &
        (Friendship.status == 'accepted')
    ).all()
    
    friend_ids = []
    for f in friendships:
        friend_id = f.receiver_id if f.sender_id == current_user.id else f.sender_id
        friend_ids.append(friend_id)
    
    # Get their active statuses
    statuses = Status.query.filter(
        Status.user_id.in_(friend_ids),
        Status.expires_at > datetime.utcnow()
    ).order_by(Status.created_at.desc()).all()
    
    # Group by user
    status_by_user = {}
    for status in statuses:
        if status.user_id not in status_by_user:
            status_by_user[status.user_id] = []
        status_by_user[status.user_id].append(status.to_dict())
    
    return jsonify({
        'statuses': status_by_user,
        'total_users': len(status_by_user)
    }), 200

@status_bp.route('/<int:status_id>', methods=['GET'])
@login_required
def get_status(status_id):
    """Get specific status"""
    from app import db, Status, StatusView
    
    status = Status.query.get(status_id)
    
    if not status:
        return jsonify({'error': 'Status not found'}), 404
    
    if status.is_expired():
        return jsonify({'error': 'Status expired'}), 410
    
    # Record view if not own status
    if status.user_id != current_user.id:
        existing_view = StatusView.query.filter_by(
            status_id=status_id,
            viewer_id=current_user.id
        ).first()
        
        if not existing_view:
            view = StatusView(status_id=status_id, viewer_id=current_user.id)
            db.session.add(view)
            status.views_count += 1
            db.session.commit()
    
    return jsonify({'status': status.to_dict()}), 200

@status_bp.route('/<int:status_id>/views', methods=['GET'])
@login_required
def status_views(status_id):
    """Get who viewed the status"""
    from app import Status, StatusView
    
    status = Status.query.get(status_id)
    
    if not status:
        return jsonify({'error': 'Status not found'}), 404
    
    if status.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    views = StatusView.query.filter_by(status_id=status_id)\
        .order_by(StatusView.viewed_at.desc()).all()
    
    return jsonify({
        'views': [v.to_dict() for v in views],
        'total': len(views)
    }), 200

@status_bp.route('/<int:status_id>', methods=['DELETE'])
@login_required
def delete_status(status_id):
    """Delete a status"""
    from app import db, Status
    
    status = Status.query.get(status_id)
    
    if not status:
        return jsonify({'error': 'Status not found'}), 404
    
    if status.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(status)
    db.session.commit()
    
    return jsonify({'message': 'Status deleted'}), 200

@status_bp.route('/cleanup', methods=['POST'])
def cleanup_expired():
    """Clean up expired statuses (can be called by cron job)"""
    from app import db, Status
    
    expired = Status.query.filter(Status.expires_at < datetime.utcnow()).all()
    
    for status in expired:
        db.session.delete(status)
    
    db.session.commit()
    
    return jsonify({
        'message': f'Cleaned up {len(expired)} expired statuses'
    }), 200