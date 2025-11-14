from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime

polls_bp = Blueprint('polls', __name__)

# ============================================
# REACTIONS
# ============================================

@polls_bp.route('/react/<int:message_id>', methods=['POST'])
@login_required
def add_reaction(message_id):
    """Add reaction to message"""
    from app import db, Message, MessageReaction
    
    data = request.get_json()
    emoji = data.get('emoji')
    
    if not emoji:
        return jsonify({'error': 'Emoji required'}), 400
    
    message = Message.query.get(message_id)
    if not message:
        return jsonify({'error': 'Message not found'}), 404
    
    # Check if already reacted with same emoji
    existing = MessageReaction.query.filter_by(
        message_id=message_id,
        user_id=current_user.id,
        emoji=emoji
    ).first()
    
    if existing:
        # Remove reaction
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'message': 'Reaction removed'}), 200
    
    # Add reaction
    reaction = MessageReaction(
        message_id=message_id,
        user_id=current_user.id,
        emoji=emoji
    )
    db.session.add(reaction)
    db.session.commit()
    
    return jsonify({
        'message': 'Reaction added',
        'reaction': reaction.to_dict()
    }), 201

@polls_bp.route('/reactions/<int:message_id>', methods=['GET'])
@login_required
def get_reactions(message_id):
    """Get all reactions for a message"""
    from app import MessageReaction
    
    reactions = MessageReaction.query.filter_by(message_id=message_id).all()
    
    # Group by emoji
    grouped = {}
    for reaction in reactions:
        if reaction.emoji not in grouped:
            grouped[reaction.emoji] = []
        grouped[reaction.emoji].append(reaction.to_dict())
    
    return jsonify({
        'reactions': grouped,
        'total': len(reactions)
    }), 200

# ============================================
# POLLS
# ============================================

@polls_bp.route('/create', methods=['POST'])
@login_required
def create_poll():
    """Create a new poll"""
    from app import db, Poll, PollOption
    
    data = request.get_json()
    
    question = data.get('question')
    options = data.get('options', [])
    group_id = data.get('group_id')
    allow_multiple = data.get('allow_multiple', False)
    is_anonymous = data.get('is_anonymous', False)
    
    if not question or len(options) < 2:
        return jsonify({'error': 'Question and at least 2 options required'}), 400
    
    poll = Poll(
        creator_id=current_user.id,
        group_id=group_id,
        question=question,
        allow_multiple=allow_multiple,
        is_anonymous=is_anonymous
    )
    db.session.add(poll)
    db.session.flush()
    
    # Add options
    for option_text in options:
        option = PollOption(poll_id=poll.id, text=option_text)
        db.session.add(option)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Poll created',
        'poll': poll.to_dict()
    }), 201

@polls_bp.route('/<int:poll_id>', methods=['GET'])
@login_required
def get_poll(poll_id):
    """Get poll details"""
    from app import Poll
    
    poll = Poll.query.get(poll_id)
    
    if not poll:
        return jsonify({'error': 'Poll not found'}), 404
    
    return jsonify({'poll': poll.to_dict()}), 200

@polls_bp.route('/<int:poll_id>/vote', methods=['POST'])
@login_required
def vote_poll(poll_id):
    """Vote on a poll"""
    from app import db, Poll, PollOption, PollVote
    
    data = request.get_json()
    option_ids = data.get('option_ids', [])
    
    if not option_ids:
        return jsonify({'error': 'Option IDs required'}), 400
    
    poll = Poll.query.get(poll_id)
    if not poll:
        return jsonify({'error': 'Poll not found'}), 404
    
    # Check if already voted
    if not poll.allow_multiple:
        existing_vote = PollVote.query.join(PollOption).filter(
            PollOption.poll_id == poll_id,
            PollVote.user_id == current_user.id
        ).first()
        
        if existing_vote:
            return jsonify({'error': 'Already voted'}), 400
    
    # Add votes
    for option_id in option_ids:
        option = PollOption.query.get(option_id)
        if option and option.poll_id == poll_id:
            vote = PollVote(option_id=option_id, user_id=current_user.id)
            db.session.add(vote)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Vote recorded',
        'poll': poll.to_dict()
    }), 200

@polls_bp.route('/<int:poll_id>', methods=['DELETE'])
@login_required
def delete_poll(poll_id):
    """Delete a poll"""
    from app import db, Poll
    
    poll = Poll.query.get(poll_id)
    
    if not poll:
        return jsonify({'error': 'Poll not found'}), 404
    
    if poll.creator_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(poll)
    db.session.commit()
    
    return jsonify({'message': 'Poll deleted'}), 200

@polls_bp.route('/group/<int:group_id>', methods=['GET'])
@login_required
def group_polls(group_id):
    """Get all polls in a group"""
    from app import Poll
    
    polls = Poll.query.filter_by(group_id=group_id)\
        .order_by(Poll.created_at.desc()).all()
    
    return jsonify({
        'polls': [p.to_dict() for p in polls]
    }), 200