# Models Package
# This file makes the models directory a Python package

from flask_sqlalchemy import SQLAlchemy

# This will be initialized in app.py
db = SQLAlchemy()

__all__ = ['db']