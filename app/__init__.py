from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config
from app.models import *
import markdown

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Для выполнения данного действия необходимо пройти процедуру аутентификации'
login_manager.login_message_category = 'warning'


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate = Migrate(app, db)
    login_manager.init_app(app)

    @app.template_filter('markdown')
    def markdown_filter(text):
        if not text:
            return ""
        html = markdown.markdown(text, extensions=['fenced_code', 'tables'])
        return html

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.blueprints.auth import auth_bp
    from app.blueprints.animals import animals_bp
    from app.blueprints.adoptions import adoptions_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(animals_bp, url_prefix='/animals')
    app.register_blueprint(adoptions_bp, url_prefix='/adoptions')

    @app.context_processor
    def inject_user_info():
        from flask_login import current_user
        return dict(current_user=current_user)

    return app