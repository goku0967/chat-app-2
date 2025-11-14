from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db, Group, User, Message

groups_bp = Blueprint('groups', __name__)

@groups_bp.route('/create', methods=['POST'])
@login_required
def create_group():
    data = request.get_json()
    
    name = data.get('name')
    description = data.get('description', '')
    member_ids = data.get('member_ids', [])
    
    if not name:
        return jsonify({'error': 'Group name required'}), 400
    
    group = Group(
        name=name,
        description=description,
        creator_id=current_user.id
    )
    
    # Add creator as member
    group.members.append(current_user)
    
    # Add other members
    for member_id in member_ids:
        user = User.query.get(member_id)
        if user and user not in group.members:
            group.members.append(user)
    
    db.session.add(group)
    db.session.commit()
    
    return jsonify({
        'message': 'Group created',
        'group': group.to_dict()
    }), 201

@groups_bp.route('/list', methods=['GET'])
@login_required
def list_groups():
    groups = current_user.groups.all()
    return jsonify({
        'groups': [g.to_dict() for g in groups]
    }), 200

@groups_bp.route('/<int:group_id>', methods=['GET'])
@login_required
def get_group(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if current_user not in group.members:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({'group': group.to_dict()}), 200

@groups_bp.route('/<int:group_id>/messages', methods=['GET'])
@login_required
def get_group_messages(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if current_user not in group.members:
        return jsonify({'error': 'Unauthorized'}), 403
    
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    messages = Message.query.filter_by(group_id=group_id)\
        .order_by(Message.created_at.desc())\
        .limit(limit)\
        .offset(offset)\
        .all()
    
    return jsonify({
        'messages': [m.to_dict() for m in reversed(messages)]
    }), 200

@groups_bp.route('/<int:group_id>/add_member', methods=['POST'])
@login_required
def add_member(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if group.creator_id != current_user.id:
        return jsonify({'error': 'Only group creator can add members'}), 403
    
    data = request.get_json()
    user_id = data.get('user_id')
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user in group.members:
        return jsonify({'error': 'User already in group'}), 400
    
    group.members.append(user)
    db.session.commit()
    
    return jsonify({'message': 'Member added'}), 200

@groups_bp.route('/<int:group_id>/remove_member', methods=['POST'])
@login_required
def remove_member(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if group.creator_id != current_user.id:
        return jsonify({'error': 'Only group creator can remove members'}), 403
    
    data = request.get_json()
    user_id = data.get('user_id')
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user == current_user:
        return jsonify({'error': 'Cannot remove yourself'}), 400
    
    if user not in group.members:
        return jsonify({'error': 'User not in group'}), 400
    
    group.members.remove(user)
    db.session.commit()
    
    return jsonify({'message': 'Member removed'}), 200

@groups_bp.route('/<int:group_id>/leave', methods=['POST'])
@login_required
def leave_group(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if current_user not in group.members:
        return jsonify({'error': 'Not a member'}), 400
    
    if group.creator_id == current_user.id:
        return jsonify({'error': 'Creator cannot leave group. Transfer ownership or delete group.'}), 400
    
    group.members.remove(current_user)
    db.session.commit()
    
    return jsonify({'message': 'Left group'}), 200

@groups_bp.route('/<int:group_id>/members', methods=['GET'])
@login_required
def get_members(group_id):
    group = Group.query.get(group_id)
    
    if not group:
        return jsonify({'error': 'Group not found'}), 404
    
    if current_user not in group.members:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({
        'members': [m.to_dict() for m in group.members]
    }), 200