from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

def init_db(db):
    class User(UserMixin, db.Model):
        __tablename__ = 'users'
        
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(80), unique=True, nullable=False, index=True)
        email = db.Column(db.String(120), unique=True, nullable=False, index=True)
        password_hash = db.Column(db.String(200), nullable=False)
        bio = db.Column(db.String(500), default='')
        avatar = db.Column(db.String(200), default='default-avatar.png')
        status = db.Column(db.String(50), default='offline')  # online, offline, away, busy
        status_message = db.Column(db.String(200), default='')  # Custom status message
        is_admin = db.Column(db.Boolean, default=False)
        is_banned = db.Column(db.Boolean, default=False)
        banned_at = db.Column(db.DateTime, nullable=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
        last_seen = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Privacy settings (JSON stored as string)
        privacy_settings = db.Column(db.Text, default='{}')
        
        # Notification preferences
        notification_preferences = db.Column(db.Text, default='{}')
        
        # Relationships
        sent_messages = db.Relationship('Message', foreign_keys='Message.sender_id', 
                                       backref='sender', lazy='dynamic')
        received_messages = db.relationship('Message', foreign_keys='Message.receiver_id', 
                                          backref='receiver', lazy='dynamic')
        
        def set_password(self, password):
            self.password_hash = generate_password_hash(password)
        
        def check_password(self, password):
            return check_password_hash(self.password_hash, password)
        
        def is_online(self):
            return self.status == 'online'
        
        def can_access(self):
            """Check if user can access the system"""
            return not self.is_banned
        
        def to_dict(self, include_private=False):
            data = {
                'id': self.id,
                'username': self.username,
                'bio': self.bio,
                'avatar': self.avatar,
                'status': self.status,
                'status_message': self.status_message,
                'created_at': self.created_at.isoformat(),
                'last_seen': self.last_seen.isoformat()
            }
            
            if include_private:
                data.update({
                    'email': self.email,
                    'is_admin': self.is_admin,
                    'is_banned': self.is_banned
                })
            
            return data
    
    return User