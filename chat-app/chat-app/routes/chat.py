from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db, Message, User
import requests
from config import Config

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/messages/<int:user_id>', methods=['GET'])
@login_required
def get_messages(user_id):
    """Get conversation between current user and another user"""
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at.desc()).limit(limit).offset(offset).all()
    
    # Mark messages as read
    for msg in messages:
        if msg.receiver_id == current_user.id and not msg.is_read:
            msg.is_read = True
    db.session.commit()
    
    return jsonify({
        'messages': [m.to_dict() for m in reversed(messages)]
    }), 200

@chat_bp.route('/gif/search', methods=['GET'])
@login_required
def search_gifs():
    """Search GIFs using Tenor API"""
    query = request.args.get('q', 'hello')
    limit = request.args.get('limit', 20, type=int)
    
    url = f"https://tenor.googleapis.com/v2/search"
    params = {
        'q': query,
        'key': Config.TENOR_API_KEY,
        'limit': limit,
        'media_filter': 'gif'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        gifs = []
        for result in data.get('results', []):
            gif_formats = result.get('media_formats', {})
            if 'gif' in gif_formats:
                gifs.append({
                    'id': result.get('id'),
                    'title': result.get('content_description', ''),
                    'url': gif_formats['gif'].get('url'),
                    'preview': gif_formats.get('tinygif', {}).get('url', gif_formats['gif'].get('url'))
                })
        
        return jsonify({'gifs': gifs}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@chat_bp.route('/gif/trending', methods=['GET'])
@login_required
def trending_gifs():
    """Get trending GIFs from Tenor"""
    limit = request.args.get('limit', 20, type=int)
    
    url = "https://tenor.googleapis.com/v2/featured"
    params = {
        'key': Config.TENOR_API_KEY,
        'limit': limit,
        'media_filter': 'gif'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        gifs = []
        for result in data.get('results', []):
            gif_formats = result.get('media_formats', {})
            if 'gif' in gif_formats:
                gifs.append({
                    'id': result.get('id'),
                    'title': result.get('content_description', ''),
                    'url': gif_formats['gif'].get('url'),
                    'preview': gif_formats.get('tinygif', {}).get('url', gif_formats['gif'].get('url'))
                })
        
        return jsonify({'gifs': gifs}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@chat_bp.route('/mark_read', methods=['POST'])
@login_required
def mark_messages_read():
    """Mark messages as read"""
    data = request.get_json()
    message_ids = data.get('message_ids', [])
    
    Message.query.filter(
        Message.id.in_(message_ids),
        Message.receiver_id == current_user.id
    ).update({'is_read': True}, synchronize_session=False)
    
    db.session.commit()
    
    return jsonify({'message': 'Messages marked as read'}), 200

@chat_bp.route('/unread_count', methods=['GET'])
@login_required
def unread_count():
    """Get count of unread messages"""
    count = Message.query.filter_by(
        receiver_id=current_user.id,
        is_read=False
    ).count()
    
    return jsonify({'count': count}), 200