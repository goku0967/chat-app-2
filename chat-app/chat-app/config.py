import os
from datetime import timedelta

class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production-2024'
    
    # Database settings
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///chat_app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set to True for SQL debugging
    
    # API Keys
    TENOR_API_KEY = 'AIzaSyDVGpa-xoE0MbB272-ZYL_mk3lK1AMKpRY'
    GEMINI_API_KEY = 'AIzaSyDVGpa-xoE0MbB272-ZYL_mk3lK1AMKpRY'
    
    # Upload settings
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'webm', 'mp3', 'wav', 'pdf', 'doc', 'docx'}
    
    # Socket.IO settings
    SOCKETIO_ASYNC_MODE = 'eventlet'
    SOCKETIO_PING_TIMEOUT = 60
    SOCKETIO_PING_INTERVAL = 25
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Theme settings
    AVAILABLE_THEMES = [
        'dark',      # Default dark theme
        'light',     # Light theme
        'cyberpunk', # Neon cyberpunk
        'ocean',     # Ocean blue
        'forest',    # Nature green
        'sunset',    # Warm sunset
        'midnight',  # Deep midnight
        'cotton',    # Soft cotton candy
    ]
    
    DEFAULT_THEME = 'dark'
    
    # Status update settings
    STATUS_DURATION_HOURS = 24
    STATUS_MAX_LENGTH = 200
    
    # Message settings
    MESSAGE_MAX_LENGTH = 5000
    MESSAGE_EDIT_TIME_LIMIT = 300  # 5 minutes in seconds
    
    # Poll settings
    POLL_MAX_OPTIONS = 10
    POLL_MIN_OPTIONS = 2
    
    # Rate limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_DEFAULT = "100 per hour"
    RATELIMIT_STORAGE_URL = "memory://"
    
    # Pagination
    MESSAGES_PER_PAGE = 50
    USERS_PER_PAGE = 20
    GROUPS_PER_PAGE = 20
    
    # Security
    BCRYPT_LOG_ROUNDS = 12
    
    # Features flags (enable/disable features)
    FEATURES = {
        'status_updates': True,
        'polls': True,
        'reactions': True,
        'voice_messages': True,
        'video_calls': True,
        'ai_chat': True,
        'gif_picker': True,
        'stickers': True,
        'file_upload': True,
        'global_search': True,
        'themes': True,
    }
    
    # Notification settings
    ENABLE_EMAIL_NOTIFICATIONS = False
    ENABLE_PUSH_NOTIFICATIONS = False
    
    # Cache settings
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Debug settings
    DEBUG = True
    TESTING = False
    
    # App info
    APP_NAME = "Ultimate Chat App"
    APP_VERSION = "2.0.0"
    APP_AUTHOR = "Your Name"
    
    @staticmethod
    def init_app(app):
        pass

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}