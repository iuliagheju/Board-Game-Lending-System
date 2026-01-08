import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Global extensions

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"


def create_app():
    """Application factory."""
    app = Flask(__name__, instance_relative_config=True)

    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        db_path = os.path.join(app.instance_path, "boardgames.sqlite")
        database_url = f"sqlite:///{db_path}"

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-boardgame-secret"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from .models import User  # pylint: disable=import-outside-toplevel

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))  # type: ignore[arg-type]

    from .routes import main_bp  # pylint: disable=import-outside-toplevel
    from .auth import auth_bp  # pylint: disable=import-outside-toplevel
    from .admin import admin_bp  # pylint: disable=import-outside-toplevel

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from .cli import register_cli_commands  # pylint: disable=import-outside-toplevel

    register_cli_commands(app)

    return app
