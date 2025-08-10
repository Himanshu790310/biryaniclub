from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Base(DeclarativeBase):
    pass

# Initialize Flask app
app = Flask(__name__)

# Load configuration
app.config.from_object('config.Config')

# Initialize database
db = SQLAlchemy(app, model_class=Base)

def create_app():
    """Application factory function"""
    
    with app.app_context():
        # Import models to ensure they are registered
        import models
        
        # Create all tables
        db.create_all()
        logger.info("Database tables created successfully")
        
        # Create default admin and delivery accounts
        from models import User
        from auth import hash_password
        from config import Config
        
        # Check and create admin user
        admin_user = User.query.filter_by(username=Config.ADMIN_USERNAME).first()
        if not admin_user:
            admin = User(
                username=Config.ADMIN_USERNAME,
                password_hash=hash_password(Config.ADMIN_PASSWORD),
                role='admin',
                full_name='Admin User',
                is_active=True
            )
            db.session.add(admin)
            logger.info("Admin user created")
        
        # Check and create delivery user
        delivery_user = User.query.filter_by(username=Config.DELIVERY_USERNAME).first()
        if not delivery_user:
            delivery = User(
                username=Config.DELIVERY_USERNAME,
                password_hash=hash_password(Config.DELIVERY_PASSWORD),
                role='delivery',
                full_name='Delivery Person',
                is_active=True
            )
            db.session.add(delivery)
            logger.info("Delivery user created")
        
        db.session.commit()
        
        # Register blueprints
        from routes import main_bp, admin_bp, delivery_bp, customer_bp, support_bp
        app.register_blueprint(main_bp)
        app.register_blueprint(admin_bp, url_prefix='/admin')
        app.register_blueprint(delivery_bp, url_prefix='/delivery')
        app.register_blueprint(customer_bp, url_prefix='/customer')
        app.register_blueprint(support_bp, url_prefix='/support')
        
    return app

# Create the application
create_app()
