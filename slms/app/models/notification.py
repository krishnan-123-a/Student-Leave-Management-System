from datetime import datetime
from enum import Enum
from sqlalchemy import Enum as SQLAEnum, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel
from app import db

class NotificationType(Enum):
    LEAVE_APPLIED = 'leave_applied'
    LEAVE_APPROVED = 'leave_approved'
    LEAVE_REJECTED = 'leave_rejected'
    LEAVE_CANCELLED = 'leave_cancelled'
    LEAVE_COMMENT = 'leave_comment'
    SYSTEM = 'system'
    INFO = 'info'
    WARNING = 'warning'
    ERROR = 'error'

class NotificationStatus(Enum):
    UNREAD = 'unread'
    READ = 'read'
    ARCHIVED = 'archived'

class Notification(BaseModel):
    """Model for system and user notifications"""
    __tablename__ = 'notification'
    
    # Foreign keys
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Notification content
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(SQLAEnum(NotificationType), nullable=False)
    status = db.Column(SQLAEnum(NotificationStatus), default=NotificationStatus.UNREAD, nullable=False)
    
    # Related entity (e.g., leave ID)
    entity_type = db.Column(db.String(50))
    entity_id = db.Column(db.Integer)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    read_at = db.Column(db.DateTime)
    
    # Relationships
    # Relationships
    sender = relationship('User', 
                         foreign_keys='Notification.sender_id',
                         backref=db.backref('sent_notifications', lazy='dynamic'))
    
    recipient = relationship('User',
                           foreign_keys='Notification.recipient_id',
                           backref=db.backref('received_notifications', lazy='dynamic'))
    
    def mark_as_read(self):
        """Mark the notification as read"""
        if self.status != NotificationStatus.READ:
            self.status = NotificationStatus.READ
            self.read_at = datetime.utcnow()
        return self
    
    def mark_as_unread(self):
        """Mark the notification as unread"""
        self.status = NotificationStatus.UNREAD
        self.read_at = None
        return self
    
    def archive(self):
        """Archive the notification"""
        self.status = NotificationStatus.ARCHIVED
        return self
    
    def to_dict(self):
        """Convert notification to dictionary for API responses"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.notification_type.value,
            'status': self.status.value,
            'is_read': self.status == NotificationStatus.READ,
            'created_at': self.created_at.isoformat(),
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'sender': {
                'id': self.sender.id,
                'name': self.sender.get_full_name(),
                'avatar': self.sender.profile_image
            } if self.sender else None,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id
        }
    
    @classmethod
    def create_leave_notification(cls, leave, notification_type, sender=None, recipient=None, message=None):
        """Helper to create a leave-related notification"""
        if not recipient and not leave.applicant:
            return None
            
        if not recipient:
            # If recipient not specified, determine based on notification type
            if notification_type in [NotificationType.LEAVE_APPROVED, NotificationType.LEAVE_REJECTED, NotificationType.LEAVE_COMMENT]:
                recipient = leave.applicant
            elif notification_type == NotificationType.LEAVE_APPLIED:
                # For leave applied, notify the faculty/approver
                # In a real app, you might have a more sophisticated way to determine the approver
                recipient = User.query.filter_by(is_faculty=True).first()
                
        if not recipient:
            return None
            
        # Default messages based on notification type
        if not message:
            if notification_type == NotificationType.LEAVE_APPLIED:
                message = f"New leave application from {leave.applicant.get_full_name()}"
            elif notification_type == NotificationType.LEAVE_APPROVED:
                message = f"Your leave application has been approved"
                if leave.approver_notes:
                    message += f": {leave.approver_notes}"
            elif notification_type == NotificationType.LEAVE_REJECTED:
                message = f"Your leave application has been rejected"
                if leave.approver_notes:
                    message += f": {leave.approver_notes}"
            elif notification_type == NotificationType.LEAVE_CANCELLED:
                message = f"Leave application has been cancelled"
        
        notification = cls(
            recipient_id=recipient.id,
            sender_id=sender.id if sender else None,
            title=f"Leave Application {notification_type.value.replace('_', ' ').title()}",
            message=message,
            notification_type=notification_type,
            entity_type='leave',
            entity_id=leave.id
        )
        
        db.session.add(notification)
        return notification
    
    def __repr__(self):
        return f'<Notification {self.id} - {self.notification_type} to {self.recipient_id}>'
