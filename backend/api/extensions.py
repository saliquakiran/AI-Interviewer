# app/extensions.py

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_cors import CORS

# Database and migrations
db = SQLAlchemy()
migrate = Migrate()

# JWT for authentication
jwt = JWTManager()

# Marshmallow for serialization/deserialization
ma = Marshmallow()

# CORS for cross-origin requests (e.g., APIs)
cors = CORS()
