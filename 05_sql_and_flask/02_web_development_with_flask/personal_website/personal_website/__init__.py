import os

from flask import Flask
from .routes import admin_bp, auth_bp, home_bp

def create_app():
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key:
        raise RuntimeError('The SECRET_KEY environment variable must be set.')

    app = Flask(__name__, instance_relative_config=True)
    app.secret_key = secret_key
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)

    return app