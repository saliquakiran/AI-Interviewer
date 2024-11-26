class Config:
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    JWT_SECRET_KEY = 'secret_key'
    SWAGGER_URL = '/api/docs'
    SWAGGER_FILE = '/static/swagger.yaml'
