from .email_service import EmailService

# Create a singleton instance of the EmailService
email_service = EmailService()

# Export the email service for use in other modules
__all__ = ['email_service', 'EmailService']
