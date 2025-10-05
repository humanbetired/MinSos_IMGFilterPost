from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from dotenv import load_dotenv
import os

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

def create_app():
    load_dotenv()

    app = Flask(
        __name__,
        static_folder='static',
        template_folder='templates'
    )

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///db.sqlite3')
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import model agar tersedia untuk Flask-Migrate
    from .models import User, Post, Comment, Like, CommentLike

    # Inisialisasi user_loader untuk Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprint
    from .routes.auth import auth_bp
    from .routes.home import home_bp
    from .routes.post import post_bp
    from .routes.comment import comment_bp
    from .routes.admin import admin_bp
    from .routes.notification import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(post_bp)
    app.register_blueprint(comment_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(notification_bp)

    return app
