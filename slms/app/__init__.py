import os
from flask import Flask
from config import Config
from app.extensions import db, login_manager, migrate, mail

def create_app(config_class=Config):
    # Create and configure the Flask application
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # Initialize email service
    from app.services import email_service
    # The email service uses the mail extension that was just initialized
    # No need to call init_app on the email service as it's a no-op

    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints
    from app.routes.auth import auth as auth_blueprint
    from app.routes.main import main as main_blueprint
    from app.routes.student import student as student_blueprint
    from app.routes.faculty import faculty as faculty_blueprint
    from app.routes.admin import admin as admin_blueprint
    from app.routes.data_processor import data_processor as data_processor_blueprint
    
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(main_blueprint)
    app.register_blueprint(student_blueprint, url_prefix='/student')
    app.register_blueprint(faculty_blueprint, url_prefix='/faculty')
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    app.register_blueprint(data_processor_blueprint, url_prefix='/data')

    # Error handlers
    from app.routes.errors import page_not_found, internal_server_error, forbidden, unauthorized
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(500, internal_server_error)
    app.register_error_handler(403, forbidden)
    app.register_error_handler(401, unauthorized)

    # Shell context
    @app.shell_context_processor
    def make_shell_context():
        return {'db': db}

    return app

from app import models
