from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_, and_

search_bp = Blueprint('search', __name__)

@search_bp.route('/messages', methods=['GET'])
@login_required
def search_messages():
    """Search through all messages"""
    from app import db, Message
    
    query = request.args.get('q', '')
    limit = request.args.get('limit', 50, type=int)
    
    if not query or len(query) < 2:
        return jsonify({'messages': []}), 200
    
    # Search in messages where user is sender or receiver
    messages = Message.query.filter(
        and_(
            or_(
                Message.sender_id == current_user.id,
                Message.receiver_id == current_user.id
            ),
            Message.content.ilike(f'%{query}%')
        )
    ).order_by(Message.created_at.desc()).limit(limit).all()
    
    return jsonify({
        'messages': [m.to_dict() for m in messages],
        'count': len(messages)
    }), 200

@search_bp.route('/global', methods=['GET'])
@login_required
def global_search():
    """Search users, groups, and messages"""
    from app import db, User, Group, Message
    
    query = request.args.get('q', '')
    
    if not query or len(query) < 2:
        return jsonify({
            'users': [],
            'groups': [],
            'messages': []
        }), 200
    
    # Search users
    users = User.query.filter(
        and_(
            User.id != current_user.id,
            or_(
                User.username.ilike(f'%{query}%'),
                User.email.ilike(f'%{query}%')
            )
        )
    ).limit(10).all()
    
    # Search groups where user is member
    groups = Group.query.filter(
        and_(
            Group.members.any(id=current_user.id),
            Group.name.ilike(f'%{query}%')
        )
    ).limit(10).all()
    
    # Search messages
    messages = Message.query.filter(
        and_(
            or_(
                Message.sender_id == current_user.id,
                Message.receiver_id == current_user.id
            ),
            Message.content.ilike(f'%{query}%')
        )
    ).limit(10).all()
    
    return jsonify({
        'users': [u.to_dict() for u in users],
        'groups': [g.to_dict() for g in groups],
        'messages': [m.to_dict() for m in messages],
        'total': len(users) + len(groups) + len(messages)
    }), 200