from flask import Flask, render_template, session, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from config import Config
import os
from datetime import datetime
# Import new routes
from routes.notifications import notifications_bp
from routes.admin import admin_bp

# Import new models
from models.notification import init_db as init_notification

# Initialize in create_app():
Notification = init_notification(db)

# Register blueprints:
app.register_blueprint(notifications_bp, url_prefix='/notifications')
app.register_blueprint(admin_bp, url_prefix='/admin')
# Initialize extensions
db = SQLAlchemy()
socketio = SocketIO()
login_manager = LoginManager()
bcrypt = Bcrypt()

# Store active users
active_users = {}
typing_users = {}

# Global model references
User = None
Friendship = None
Message = None
Group = None
group_members = None
Status = None
StatusView = None
MessageReaction = None
Poll = None
PollOption = None
PollVote = None

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please login to access this page'
    login_manager.login_message_category = 'info'
    
    # Create upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Import and initialize models
    with app.app_context():
        from models.user import init_db as init_user
        from models.friendship import init_db as init_friendship
        from models.message import init_db as init_message
        from models.group import init_db as init_group
        from models.status import init_db as init_status
        from models.reactions import init_db as init_reactions
        
        global User, Friendship, Message, Group, group_members, Status, StatusView
        global MessageReaction, Poll, PollOption, PollVote
        
        User = init_user(db)
        Friendship = init_friendship(db)
        Message = init_message(db)
        Group, group_members = init_group(db)
        Status, StatusView = init_status(db)
        MessageReaction, Poll, PollOption, PollVote = init_reactions(db)
        
        # Create tables
        db.create_all()
        
        # User loader for Flask-Login
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))
    
    # Import routes
    from routes.auth import auth_bp
    from routes.chat import chat_bp
    from routes.friends import friends_bp
    from routes.groups import groups_bp
    from routes.ai import ai_bp
    from routes.search import search_bp
    from routes.status import status_bp
    from routes.polls import polls_bp
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(chat_bp, url_prefix='/chat')
    app.register_blueprint(friends_bp, url_prefix='/friends')
    app.register_blueprint(groups_bp, url_prefix='/groups')
    app.register_blueprint(ai_bp, url_prefix='/ai')
    app.register_blueprint(search_bp, url_prefix='/search')
    app.register_blueprint(status_bp, url_prefix='/status')
    app.register_blueprint(polls_bp, url_prefix='/polls')
    
    # Main route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return render_template('chat.html')
        return render_template('login.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('500.html'), 500
    
    return app

# Socket.IO events
@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        active_users[current_user.id] = request.sid
        current_user.status = 'online'
        current_user.last_seen = datetime.utcnow()
        db.session.commit()
        
        # Notify all users
        emit('user_status', {
            'user_id': current_user.id,
            'username': current_user.username,
            'status': 'online'
        }, broadcast=True)
        
        print(f"User {current_user.username} connected")

@socketio.on('disconnect')
def handle_disconnect():
    if current_user.is_authenticated:
        active_users.pop(current_user.id, None)
        current_user.status = 'offline'
        current_user.last_seen = datetime.utcnow()
        db.session.commit()
        
        emit('user_status', {
            'user_id': current_user.id,
            'username': current_user.username,
            'status': 'offline'
        }, broadcast=True)
        
        print(f"User {current_user.username} disconnected")

@socketio.on('send_message')
def handle_send_message(data):
    if not current_user.is_authenticated:
        return
    
    try:
        message = Message(
            sender_id=current_user.id,
            receiver_id=data.get('receiver_id'),
            group_id=data.get('group_id'),
            content=data['content'],
            message_type=data.get('type', 'text')
        )
        db.session.add(message)
        db.session.commit()
        
        message_data = message.to_dict()
        
        if data.get('group_id'):
            emit('new_message', message_data, room=f"group_{data['group_id']}")
        else:
            # Send to receiver
            if data.get('receiver_id') in active_users:
                emit('new_message', message_data, room=active_users[data['receiver_id']])
            # Send to sender (for multiple devices)
            emit('new_message', message_data, room=request.sid)
            
        print(f"Message sent: {message.id}")
    except Exception as e:
        print(f"Error sending message: {e}")
        emit('error', {'message': 'Failed to send message'})

@socketio.on('join_chat')
def handle_join_chat(data):
    if not current_user.is_authenticated:
        return
    
    if data.get('group_id'):
        room = f"group_{data['group_id']}"
        join_room(room)
        emit('joined_room', {'room': room})
        print(f"User {current_user.username} joined {room}")
    elif data.get('user_id'):
        room = f"user_{current_user.id}"
        join_room(room)
        emit('joined_room', {'room': room})

@socketio.on('leave_chat')
def handle_leave_chat(data):
    if data.get('group_id'):
        room = f"group_{data['group_id']}"
        leave_room(room)
    elif data.get('user_id'):
        room = f"user_{current_user.id}"
        leave_room(room)

@socketio.on('typing')
def handle_typing(data):
    if not current_user.is_authenticated:
        return
    
    typing_data = {
        'user_id': current_user.id,
        'username': current_user.username,
        'is_typing': data.get('is_typing', True)
    }
    
    if data.get('group_id'):
        emit('user_typing', typing_data, 
             room=f"group_{data['group_id']}", 
             include_self=False)
    elif data.get('receiver_id'):
        if data['receiver_id'] in active_users:
            emit('user_typing', typing_data, 
                 room=active_users[data['receiver_id']])

@socketio.on('voice_call')
def handle_voice_call(data):
    if not current_user.is_authenticated:
        return
    
    call_data = {
        'caller_id': current_user.id,
        'caller_name': current_user.username,
        'caller_avatar': current_user.avatar,
        'call_type': 'voice'
    }
    
    receiver_id = data.get('receiver_id')
    if receiver_id in active_users:
        emit('incoming_call', call_data, room=active_users[receiver_id])

@socketio.on('video_call')
def handle_video_call(data):
    if not current_user.is_authenticated:
        return
    
    call_data = {
        'caller_id': current_user.id,
        'caller_name': current_user.username,
        'caller_avatar': current_user.avatar,
        'call_type': 'video'
    }
    
    receiver_id = data.get('receiver_id')
    if receiver_id in active_users:
        emit('incoming_call', call_data, room=active_users[receiver_id])

@socketio.on('call_response')
def handle_call_response(data):
    """Handle call accept/reject"""
    caller_id = data.get('caller_id')
    accepted = data.get('accepted', False)
    
    if caller_id in active_users:
        emit('call_response', {
            'accepted': accepted,
            'responder_id': current_user.id,
            'responder_name': current_user.username
        }, room=active_users[caller_id])

@socketio.on('message_deleted')
def handle_message_deleted(data):
    """Broadcast message deletion"""
    emit('message_deleted', data, broadcast=True)

@socketio.on('message_edited')
def handle_message_edited(data):
    """Broadcast message edit"""
    emit('message_edited', data, broadcast=True)

@socketio.on('reaction_added')
def handle_reaction_added(data):
    """Broadcast reaction addition"""
    emit('reaction_added', data, broadcast=True)

if __name__ == '__main__':
    app = create_app()
    print("=" * 50)
    print("🚀 Chat App Starting...")
    print("=" * 50)
    print("✅ Server running on http://localhost:5000")
    print("✅ 30+ Features Loaded")
    print("✅ 8 Themes Available")
    print("✅ Real-time Chat Active")
    print("=" * 50)
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)