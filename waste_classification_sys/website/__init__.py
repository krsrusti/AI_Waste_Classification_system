from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager

db = SQLAlchemy()
DB_NAME = "database.db"


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'hjshjhdjah_kjshkjdhjs'  # You can change this to a secure key
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    db.init_app(app)

    # -------------------- BLUEPRINTS --------------------
    from .views import views
    from .auth import auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')  # handles login/signup

    # -------------------- DATABASE --------------------
    from .models import User  # Only import User, no Note model needed
    with app.app_context():
        db.create_all()

    # -------------------- LOGIN MANAGER --------------------
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'  # redirect to login page if user not logged in
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app


# Optional: create database manually if not exists
def create_database(app):
    if not path.exists('website/' + DB_NAME):
        db.create_all(app=app)
        print('Created Database!')
