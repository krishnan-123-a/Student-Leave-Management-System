from datetime import datetime
from .base import BaseModel
from app import db

class LeaveComment(BaseModel):
    """Model for comments on leave applications"""
    __tablename__ = 'leave_comment'
    
    # Foreign keys
    leave_id = db.Column(db.Integer, db.ForeignKey('leave.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    # Comment details
    comment = db.Column(db.Text, nullable=False)
    is_private = db.Column(db.Boolean, default=False, nullable=False)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('leave_comments', lazy='dynamic'))
    
    def to_dict(self):
        """Convert comment to dictionary for API responses"""
        return {
            'id': self.id,
            'leave_id': self.leave_id,
            'user_id': self.user_id,
            'user_name': self.user.get_full_name(),
            'comment': self.comment,
            'is_private': self.is_private,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<LeaveComment {self.id} on Leave {self.leave_id}>'
