from datetime import datetime

def init_db(db):
    class MessageReaction(db.Model):
        __tablename__ = 'message_reactions'
        
        id = db.Column(db.Integer, primary_key=True)
        message_id = db.Column(db.Integer, db.ForeignKey('messages.id'), nullable=False)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        emoji = db.Column(db.String(10), nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        user = db.relationship('User')
        message = db.relationship('Message', backref='reactions')
        
        def to_dict(self):
            return {
                'id': self.id,
                'message_id': self.message_id,
                'user_id': self.user_id,
                'username': self.user.username,
                'emoji': self.emoji,
                'created_at': self.created_at.isoformat()
            }
    
    class Poll(db.Model):
        __tablename__ = 'polls'
        
        id = db.Column(db.Integer, primary_key=True)
        creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        group_id = db.Column(db.Integer, db.ForeignKey('groups.id'))
        question = db.Column(db.String(500), nullable=False)
        allow_multiple = db.Column(db.Boolean, default=False)
        is_anonymous = db.Column(db.Boolean, default=False)
        closes_at = db.Column(db.DateTime, nullable=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        creator = db.relationship('User')
        options = db.relationship('PollOption', backref='poll', lazy='dynamic', cascade='all, delete-orphan')
        
        def to_dict(self):
            return {
                'id': self.id,
                'creator_id': self.creator_id,
                'creator_username': self.creator.username,
                'group_id': self.group_id,
                'question': self.question,
                'allow_multiple': self.allow_multiple,
                'is_anonymous': self.is_anonymous,
                'closes_at': self.closes_at.isoformat() if self.closes_at else None,
                'created_at': self.created_at.isoformat(),
                'options': [o.to_dict() for o in self.options],
                'total_votes': sum(o.votes.count() for o in self.options)
            }
    
    class PollOption(db.Model):
        __tablename__ = 'poll_options'
        
        id = db.Column(db.Integer, primary_key=True)
        poll_id = db.Column(db.Integer, db.ForeignKey('polls.id'), nullable=False)
        text = db.Column(db.String(200), nullable=False)
        
        # Relationships
        votes = db.relationship('PollVote', backref='option', lazy='dynamic', cascade='all, delete-orphan')
        
        def to_dict(self):
            return {
                'id': self.id,
                'poll_id': self.poll_id,
                'text': self.text,
                'votes': self.votes.count(),
                'voters': [v.to_dict() for v in self.votes]
            }
    
    class PollVote(db.Model):
        __tablename__ = 'poll_votes'
        
        id = db.Column(db.Integer, primary_key=True)
        option_id = db.Column(db.Integer, db.ForeignKey('poll_options.id'), nullable=False)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # Relationships
        user = db.relationship('User')
        
        def to_dict(self):
            return {
                'user_id': self.user_id,
                'username': self.user.username,
                'created_at': self.created_at.isoformat()
            }
    
    return MessageReaction, Poll, PollOption, PollVote