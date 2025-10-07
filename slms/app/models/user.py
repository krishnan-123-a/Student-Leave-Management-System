from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from sqlalchemy.orm import validates, relationship
import re
from .base import BaseModel
from app import db, login_manager

# Association table for many-to-many relationship between User and Role
user_roles = db.Table('user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True)
)

class Role(BaseModel):
    """Role model to define user roles (admin, faculty, student)"""
    __tablename__ = 'role'
    
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    
    def __repr__(self):
        return f"<Role {self.name}>"

class User(UserMixin, BaseModel):
    """User model for authentication and basic user information"""
    __tablename__ = 'user'
    
    # User information
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    phone_number = db.Column(db.String(20))
    profile_image = db.Column(db.String(100), default='default.jpg')
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    roles = relationship('Role', secondary=user_roles, backref=db.backref('users', lazy='dynamic'))
    
    # String-based relationships to avoid circular imports
    leaves = relationship('Leave', 
                         foreign_keys='Leave.user_id',
                         backref=db.backref('applicant', lazy='joined'),
                         lazy='dynamic')
    
    received_notifications = relationship('Notification',
                                       foreign_keys='Notification.recipient_id',
                                       backref=db.backref('recipient', lazy='joined'),
                                       lazy='dynamic')
    
    sent_notifications = relationship('Notification',
                                    foreign_keys='Notification.sender_id',
                                    backref=db.backref('sender', lazy='joined'),
                                    lazy='dynamic')
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        # Set default role as student if not specified
        if not self.roles:
            default_role = Role.query.filter_by(name='student').first()
            if default_role:
                self.roles.append(default_role)
    
    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role_name):
        """Check if user has the specified role"""
        return any(role.name == role_name for role in self.roles)
    
    def is_admin(self):
        return self.has_role('admin')
    
    def is_faculty(self):
        return self.has_role('faculty')
    
    def is_student(self):
        return self.has_role('student')
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @validates('email')
    def validate_email(self, key, email):
        if not email:
            raise ValueError("Email is required")
        if User.query.filter(User.email == email).filter(User.id != self.id).first():
            raise ValueError("Email already registered")
        if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            raise ValueError("Invalid email format")
        return email
    
    @validates('username')
    def validate_username(self, key, username):
        if not username:
            raise ValueError("Username is required")
        if User.query.filter(User.username == username).filter(User.id != self.id).first():
            raise ValueError("Username already taken")
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError("Username can only contain letters, numbers, and underscores")
        return username
    
    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class UserRole(db.Model):
    """Association table for additional attributes on the user-role relationship"""
    __tablename__ = 'user_role'
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Additional attributes specific to the user-role relationship
    is_primary = db.Column(db.Boolean, default=False)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('role_associations', lazy='dynamic'))
    role = db.relationship('Role', backref=db.backref('user_associations', lazy='dynamic'))
    
    def __repr__(self):
        return f'<UserRole user_id={self.user_id} role_id={self.role_id}>'
