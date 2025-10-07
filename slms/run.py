import os
from app import create_app, db
from app.models.user import User, Role

def create_admin():
    """Create admin user if it doesn't exist"""
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin', description='Administrator')
        db.session.add(admin_role)
        db.session.commit()
    
    admin = User.query.filter_by(email=app.config['ADMIN_EMAIL']).first()
    if not admin:
        admin = User(
            email=app.config['ADMIN_EMAIL'],
            username='admin',
            first_name='Admin',
            last_name='User',
            password='admin123',  # This should be changed after first login
            is_active=True
        )
        admin.roles.append(admin_role)
        db.session.add(admin)
        db.session.commit()
        print('Created default admin user')

if __name__ == '__main__':
    app = create_app()
    
    # Create database tables and admin user
    with app.app_context():
        db.create_all()
        create_admin()
    
    # Run the application
    app.run(host='0.0.0.0', port=5001, debug=True)
