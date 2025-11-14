from datetime import datetime

def init_db(db):
    class Notification(db.Model):
        __tablename__ = 'notifications'
        
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        type = db.Column(db.String(50), nullable=False)  # message, friend_request, mention, etc.
        title = db.Column(db.String(200), nullable=False)
        content = db.Column(db.Text, nullable=False)
        link = db.Column(db.String(500))  # Link to related content
        icon = db.Column(db.String(50))  # Font Awesome icon class
        is_read = db.Column(db.Boolean, default=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        user = db.relationship('User', backref='notifications')
        
        def to_dict(self):
            return {
                'id': self.id,
                'user_id': self.user_id,
                'type': self.type,
                'title': self.title,
                'content': self.content,
                'link': self.link,
                'icon': self.icon or self.get_default_icon(),
                'is_read': self.is_read,
                'created_at': self.created_at.isoformat(),
                'time_ago': self.get_time_ago()
            }
        
        def get_default_icon(self):
            """Get default icon based on notification type"""
            icons = {
                'message': 'fa-comment',
                'friend_request': 'fa-user-plus',
                'friend_accepted': 'fa-user-check',
                'group_invite': 'fa-users',
                'mention': 'fa-at',
                'reaction': 'fa-heart',
                'poll': 'fa-poll',
                'status': 'fa-circle',
                'call': 'fa-phone',
            }
            return icons.get(self.type, 'fa-bell')
        
        def get_time_ago(self):
            """Get human-readable time difference"""
            now = datetime.utcnow()
            diff = now - self.created_at
            
            seconds = diff.total_seconds()
            
            if seconds < 60:
                return 'Just now'
            elif seconds < 3600:
                minutes = int(seconds / 60)
                return f'{minutes}m ago'
            elif seconds < 86400:
                hours = int(seconds / 3600)
                return f'{hours}h ago'
            elif seconds < 604800:
                days = int(seconds / 86400)
                return f'{days}d ago'
            else:
                return self.created_at.strftime('%b %d')
        
        @staticmethod
        def create_notification(user_id, type, title, content, link=None):
            """Helper to create notification"""
            notif = Notification(
                user_id=user_id,
                type=type,
                title=title,
                content=content,
                link=link
            )
            return notif
    
    return Notification