from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db, User, Friendship
from sqlalchemy import or_, and_

friends_bp = Blueprint('friends', __name__)

@friends_bp.route('/send_request', methods=['POST'])
@login_required
def send_friend_request():
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    
    if not receiver_id:
        return jsonify({'error': 'Receiver ID required'}), 400
    
    if receiver_id == current_user.id:
        return jsonify({'error': 'Cannot send friend request to yourself'}), 400
    
    receiver = User.query.get(receiver_id)
    if not receiver:
        return jsonify({'error': 'User not found'}), 404
    
    # Check if friendship already exists
    existing = Friendship.query.filter(
        or_(
            and_(Friendship.sender_id == current_user.id, Friendship.receiver_id == receiver_id),
            and_(Friendship.sender_id == receiver_id, Friendship.receiver_id == current_user.id)
        )
    ).first()
    
    if existing:
        return jsonify({'error': 'Friend request already exists'}), 400
    
    friendship = Friendship(sender_id=current_user.id, receiver_id=receiver_id)
    db.session.add(friendship)
    db.session.commit()
    
    return jsonify({
        'message': 'Friend request sent',
        'friendship': friendship.to_dict()
    }), 201

@friends_bp.route('/accept_request/<int:request_id>', methods=['POST'])
@login_required
def accept_friend_request(request_id):
    friendship = Friendship.query.get(request_id)
    
    if not friendship:
        return jsonify({'error': 'Friend request not found'}), 404
    
    if friendship.receiver_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    friendship.status = 'accepted'
    db.session.commit()
    
    return jsonify({
        'message': 'Friend request accepted',
        'friendship': friendship.to_dict()
    }), 200

@friends_bp.route('/reject_request/<int:request_id>', methods=['POST'])
@login_required
def reject_friend_request(request_id):
    friendship = Friendship.query.get(request_id)
    
    if not friendship:
        return jsonify({'error': 'Friend request not found'}), 404
    
    if friendship.receiver_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    friendship.status = 'rejected'
    db.session.commit()
    
    return jsonify({'message': 'Friend request rejected'}), 200

@friends_bp.route('/list', methods=['GET'])
@login_required
def list_friends():
    # Get accepted friendships
    friendships = Friendship.query.filter(
        or_(
            and_(Friendship.sender_id == current_user.id, Friendship.status == 'accepted'),
            and_(Friendship.receiver_id == current_user.id, Friendship.status == 'accepted')
        )
    ).all()
    
    friends = []
    for friendship in friendships:
        friend = friendship.receiver if friendship.sender_id == current_user.id else friendship.sender
        friends.append(friend.to_dict())
    
    return jsonify({'friends': friends}), 200

@friends_bp.route('/pending', methods=['GET'])
@login_required
def pending_requests():
    # Get pending requests received by current user
    requests = Friendship.query.filter_by(
        receiver_id=current_user.id,
        status='pending'
    ).all()
    
    return jsonify({
        'requests': [r.to_dict() for r in requests]
    }), 200

@friends_bp.route('/search', methods=['GET'])
@login_required
def search_users():
    query = request.args.get('q', '')
    
    if not query:
        return jsonify({'users': []}), 200
    
    users = User.query.filter(
        User.username.ilike(f'%{query}%'),
        User.id != current_user.id
    ).limit(20).all()
    
    return jsonify({
        'users': [u.to_dict() for u in users]
    }), 200

@friends_bp.route('/remove/<int:friend_id>', methods=['DELETE'])
@login_required
def remove_friend(friend_id):
    friendship = Friendship.query.filter(
        or_(
            and_(Friendship.sender_id == current_user.id, Friendship.receiver_id == friend_id),
            and_(Friendship.sender_id == friend_id, Friendship.receiver_id == current_user.id)
        ),
        Friendship.status == 'accepted'
    ).first()
    
    if not friendship:
        return jsonify({'error': 'Friendship not found'}), 404
    
    db.session.delete(friendship)
    db.session.commit()
    
    return jsonify({'message': 'Friend removed'}), 200