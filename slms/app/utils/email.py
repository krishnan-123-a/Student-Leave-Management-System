from flask import current_app, render_template, url_for
from app.services import email_service

# Legacy functions for backward compatibility

def send_leave_notification(leave, action, recipient_email, message=None):
    """
    Send a notification email about leave application status change
    
    Args:
        leave: The leave application object
        action: The action taken on the leave (e.g., 'approved', 'rejected')
        recipient_email: Email address of the recipient
        message: Optional message to include in the notification
    """
    try:
        subject = f"Leave Application {action.capitalize()}"
        
        # Generate the leave view URL
        leave_url = url_for('student.view_leave', leave_id=leave.id, _external=True)
        
        # Render email templates
        text_body = render_template(
            'email/leave_notification.txt',
            leave=leave,
            action=action,
            message=message,
            leave_url=leave_url
        )
        
        html_body = render_template(
            'email/leave_notification.html',
            leave=leave,
            action=action,
            message=message,
            leave_url=leave_url
        )
        
        # Send the email
        return send_email(
            subject=subject,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@slms.com'),
            recipients=[recipient_email],
            text_body=text_body,
            html_body=html_body
        )
    except Exception as e:
        current_app.logger.error(f'Error sending leave notification email: {str(e)}')
        if current_app.config.get('DEBUG'):
            raise
        return False

def send_async_email(app, msg):
    """Legacy async email function that uses the email service"""
    return email_service.send_async_email(app, msg)

def send_email(subject, sender, recipients, text_body, html_body=None, attachments=None, sync=False):
    """Legacy email sending function that uses the email service"""
    return email_service.send_email(
        subject=subject,
        sender=sender,
        recipients=recipients,
        text_body=text_body,
        html_body=html_body,
        attachments=attachments,
        sync=sync
    )

def send_password_reset_email(user):
    """Send a password reset email to the user"""
    try:
        token = user.get_reset_password_token()
        return send_email(
            subject='[SLMS] Reset Your Password',
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@slms.com'),
            recipients=[user.email],
            text_body=render_template('email/reset_password.txt', user=user, token=token),
            html_body=render_template('email/reset_password.html', user=user, token=token)
        )
    except Exception as e:
        current_app.logger.error(f'Error sending password reset email: {str(e)}')
        return False

def send_leave_status_email(leave, status_change):
    """
    Send an email notification about leave status change
    
    Args:
        leave (Leave): The leave application
        status_change (str): Description of the status change (e.g., 'Approved', 'Rejected')
    """
    if not leave.user or not leave.user.email:
        current_app.logger.warning(f'No email address found for user {getattr(leave.user, "id", "unknown")}')
        return False
        
    try:
        subject = f'[SLMS] Leave Application {status_change} - {leave.leave_type.value}'
        
        return send_email(
            subject=subject,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@slms.com'),
            recipients=[leave.user.email],
            text_body=render_template('email/leave_status.txt', 
                                   leave=leave, 
                                   status_change=status_change,
                                   user=leave.user),
            html_body=render_template('email/leave_status.html',
                                   leave=leave,
                                   status_change=status_change,
                                   user=leave.user)
        )
    except Exception as e:
        current_app.logger.error(f'Error sending leave status email: {str(e)}')
        if current_app.config.get('DEBUG'):
            raise
        return False
