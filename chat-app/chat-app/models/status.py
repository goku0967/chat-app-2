from datetime import datetime, timedelta

def init_db(db):
    class Status(db.Model):
        __tablename__ = 'status_updates'
        
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        content = db.Column(db.Text, nullable=False)
        media_url = db.Column(db.String(500))
        media_type = db.Column(db.String(20), default='text')  # text, image, video
        background_color = db.Column(db.String(20), default='#7289da')
        font_style = db.Column(db.String(50), default='normal')
        views_count = db.Column(db.Integer, default=0)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        expires_at = db.Column(db.DateTime, default=lambda: datetime.utcnow() + timedelta(hours=24))
        
        # Relationships
        user = db.relationship('User', backref='status_updates')
        views = db.relationship('StatusView', backref='status', lazy='dynamic', cascade='all, delete-orphan')
        
        def is_expired(self):
            return datetime.utcnow() > self.expires_at
        
        def to_dict(self):
            return {
                'id': self.id,
                'user_id': self.user_id,
                'username': self.user.username,
                'user_avatar': self.user.avatar,
                'content': self.content,
                'media_url': self.media_url,
                'media_type': self.media_type,
                'background_color': self.background_color,
                'font_style': self.font_style,
                'views_count': self.views_count,
                'created_at': self.created_at.isoformat(),
                'expires_at': self.expires_at.isoformat(),
                'is_expired': self.is_expired(),
                'time_left': str(self.expires_at - datetime.utcnow())
            }
    
    class StatusView(db.Model):
        __tablename__ = 'status_views'
        
        id = db.Column(db.Integer, primary_key=True)
        status_id = db.Column(db.Integer, db.ForeignKey('status_updates.id'), nullable=False)
        viewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        viewed_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        viewer = db.relationship('User')
        
        def to_dict(self):
            return {
                'viewer_id': self.viewer_id,
                'viewer_username': self.viewer.username,
                'viewer_avatar': self.viewer.avatar,
                'viewed_at': self.viewed_at.isoformat()
            }
    
    return Status, StatusView