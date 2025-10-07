import logging
from threading import Thread
from flask import current_app, render_template
from flask_mail import Message
from app.extensions import mail

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self, app=None):
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the email service with the Flask app.
        This is a no-op since the mail extension is already initialized in extensions.py
        """
        pass
        
    @property
    def is_configured(self):
        """Check if email is properly configured"""
        return (hasattr(current_app, 'config') and 
                current_app.config.get('MAIL_SERVER') and 
                current_app.config.get('MAIL_PORT'))
    
    def send_async_email(self, app, msg):
        try:
            with app.app_context():
                mail.send(msg)
            logger.info(f'Email sent to {msg.recipients}')
            return True
        except Exception as e:
            logger.error(f'Failed to send email: {str(e)}')
            return False
    
    def send_email(self, subject, sender, recipients, text_body, html_body=None, attachments=None, sync=False):
        if not mail or not hasattr(mail, 'send'):
            logger.error('Mail extension not properly initialized.')
            return False
            
        if not current_app or not current_app.config.get('MAIL_SERVER'):
            logger.warning('Email not configured. Set MAIL_SERVER and related settings.')
            return False
            
        try:
            msg = Message(subject, sender=sender, recipients=recipients)
            msg.body = text_body
            if html_body:
                msg.html = html_body
            
            if attachments:
                for attachment in attachments:
                    if isinstance(attachment, (list, tuple)) and len(attachment) >= 2:
                        msg.attach(*attachment[:3])
            
            if sync or (current_app and current_app.config.get('TESTING')):
                return mail.send(msg) is None  # Returns True if sent successfully
            else:
                app = current_app._get_current_object()
                Thread(target=self.send_async_email, args=(app, msg)).start()
                return True
        except Exception as e:
            logger.error(f'Error sending email: {str(e)}')
            if current_app and current_app.config.get('DEBUG'):
                raise
            return False

# Create a singleton instance
email_service = EmailService()
