from datetime import datetime, date
from enum import Enum
from sqlalchemy import Enum as SQLAEnum, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel
from app import db

class LeaveStatus(Enum):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    CANCELLED = 'cancelled'

class LeaveType(Enum):
    SICK_LEAVE = 'sick_leave'
    CASUAL_LEAVE = 'casual_leave'
    EMERGENCY_LEAVE = 'emergency_leave'
    VACATION = 'vacation'
    OTHER = 'other'

class Leave(BaseModel):
    """Model for leave applications"""
    __tablename__ = 'leave'
    
    __tablename__ = 'leave'
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    
    # Leave details
    leave_type = db.Column(SQLAEnum(LeaveType), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(SQLAEnum(LeaveStatus), default=LeaveStatus.PENDING, nullable=False)
    document_path = db.Column(db.String(200), nullable=True)
    
    # Relationships
    user = relationship('User', foreign_keys=[user_id], backref=db.backref('leaves', lazy='dynamic'))
    comments = relationship('LeaveComment', backref='leave', lazy='dynamic', cascade='all, delete-orphan')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # For faculty approval
    approver_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    approver_notes = db.Column(db.Text)
    approved_at = db.Column(db.DateTime)
    
    # Relationships
    approver = db.relationship('User', foreign_keys=[approver_id], backref=db.backref('approved_leaves', lazy='dynamic'))
    
    @property
    def duration(self):
        """Calculate the duration of the leave in days"""
        return (self.end_date - self.start_date).days + 1
    
    @property
    def is_editable(self):
        """Check if the leave application can be edited"""
        return self.status == LeaveStatus.PENDING
    
    @property
    def is_cancellable(self):
        """Check if the leave application can be cancelled"""
        return self.status in [LeaveStatus.PENDING, LeaveStatus.APPROVED] and \
               self.start_date > datetime.utcnow().date()
    
    def approve(self, approver, notes=None):
        """Approve the leave application"""
        self.status = LeaveStatus.APPROVED
        self.approver_id = approver.id
        self.approver_notes = notes
        self.approved_at = datetime.utcnow()
        db.session.add(self)
        
    def reject(self, approver, notes=None):
        """Reject the leave application"""
        self.status = LeaveStatus.REJECTED
        self.approver_id = approver.id
        self.approver_notes = notes
        self.approved_at = datetime.utcnow()
        db.session.add(self)
    
    def cancel(self):
        """Cancel the leave application"""
        self.status = LeaveStatus.CANCELLED
        db.session.add(self)
    
    def to_dict(self):
        """Convert leave object to dictionary for API responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.applicant.get_full_name(),
            'leave_type': self.leave_type.value,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'duration': self.duration,
            'reason': self.reason,
            'status': self.status.value,
            'document_path': self.document_path,
            'created_at': self.created_at.isoformat(),
            'approver_id': self.approver_id,
            'approver_name': self.approver.get_full_name() if self.approver else None,
            'approver_notes': self.approver_notes,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None
        }
    
    def __repr__(self):
        return f'<Leave {self.id} - {self.leave_type} ({self.status})>'

# Add model for leave balance if needed
class LeaveBalance(BaseModel):
    """Model to track leave balances for users"""
    __tablename__ = 'leave_balance'
    
    # Composite primary key would be better here, but we'll stick with a single primary key for now
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, primary_key=True)
    leave_type = db.Column(SQLAEnum(LeaveType), nullable=False, primary_key=True)
    year = db.Column(db.Integer, default=lambda: date.today().year, nullable=False, primary_key=True)
    
    # Leave balance details
    total_days = db.Column(db.Integer, default=0, nullable=False)
    used_days = db.Column(db.Integer, default=0, nullable=False)
    
    # Relationships
    user = relationship('User', backref=db.backref('leave_balances', lazy='dynamic'))
    
    @property
    def remaining_days(self):
        return self.total_days - self.used_days
    
    @classmethod
    def get_or_create(cls, user_id, leave_type, year=None):
        """Get or create a leave balance record"""
        if year is None:
            year = datetime.utcnow().year
            
        balance = cls.query.filter_by(
            user_id=user_id,
            leave_type=leave_type,
            year=year
        ).first()
        
        if not balance:
            # Default values for new leave balance
            defaults = {
                LeaveType.SICK_LEAVE: 12,
                LeaveType.CASUAL_LEAVE: 12,
                LeaveType.EMERGENCY_LEAVE: 5,
                LeaveType.VACATION: 30
            }
            
            balance = cls(
                user_id=user_id,
                leave_type=leave_type,
                total_days=defaults.get(leave_type, 0),
                used_days=0,
                year=year
            )
            db.session.add(balance)
            
        return balance
    
    def __repr__(self):
        return f'<LeaveBalance user_id={self.user_id} {self.leave_type.value} {self.remaining_days}/{self.total_days}>'
