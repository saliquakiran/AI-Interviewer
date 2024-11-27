import os

class Config:
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///app.db')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'secret_key')
    SWAGGER_URL = '/docs'
    SWAGGER_FILE = '/static/swagger.yaml'
