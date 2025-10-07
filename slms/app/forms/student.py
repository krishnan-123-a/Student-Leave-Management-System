from datetime import date, timedelta
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, FileField, BooleanField, SubmitField, IntegerField, HiddenField, PasswordField
from wtforms.validators import DataRequired, Length, Optional, ValidationError, NumberRange, Email, EqualTo
from flask_wtf.file import FileField, FileAllowed
from app.models import Leave, LeaveType, LeaveStatus

class LeaveApplicationForm(FlaskForm):
    """Form for students to apply for leave"""
    leave_type = SelectField('Leave Type',
                           choices=[(t.value, t.value.replace('_', ' ').title()) 
                                   for t in LeaveType],
                           validators=[DataRequired()],
                           render_kw={"class": "form-control"})
    
    start_date = DateField('Start Date',
                         validators=[DataRequired()],
                         format='%Y-%m-%d',
                         render_kw={"class": "form-control datepicker",
                                  "placeholder": "YYYY-MM-DD"})
    
    end_date = DateField('End Date',
                       validators=[DataRequired()],
                       format='%Y-%m-%d',
                       render_kw={"class": "form-control datepicker",
                                "placeholder": "YYYY-MM-DD"})
    
    reason = TextAreaField('Reason for Leave',
                         validators=[DataRequired(), Length(max=1000)],
                         render_kw={"class": "form-control",
                                  "rows": 4,
                                  "placeholder": "Please provide a detailed reason for your leave request"})
    
    emergency_contact = StringField('Emergency Contact',
                                   validators=[DataRequired(), Length(max=100)],
                                   render_kw={"class": "form-control",
                                             "placeholder": "Name and phone number of emergency contact"})
    
    supporting_document = FileField('Supporting Document',
                                   validators=[
                                       Optional(),
                                       FileAllowed(['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'], 
                                                 'Only documents and images are allowed')
                                   ],
                                   render_kw={"class": "form-control-file"})
    
    submit = SubmitField('Submit Leave Application',
                       render_kw={"class": "btn btn-primary"})
    
    def validate_end_date(self, field):
        """Validate that end date is not before start date"""
        if self.start_date.data and field.data:
            if field.data < self.start_date.data:
                raise ValidationError('End date must be after start date')
            
            # Check if leave duration exceeds maximum allowed (e.g., 30 days)
            max_days = 30
            if (field.data - self.start_date.data).days > max_days:
                raise ValidationError(f'Leave duration cannot exceed {max_days} days. Please contact administration for longer leaves.')
    
    def validate_start_date(self, field):
        """Validate that start date is not in the past"""
        if field.data and field.data < date.today():
            raise ValidationError('Start date cannot be in the past')


class EditLeaveApplicationForm(LeaveApplicationForm):
    """Form for students to edit their pending leave applications"""
    def __init__(self, *args, **kwargs):
        super(EditLeaveApplicationForm, self).__init__(*args, **kwargs)
        self.submit.label.text = 'Update Leave Application'
    
    def validate_start_date(self, field):
        """Override to allow past dates for editing"""
        pass


class CancelLeaveForm(FlaskForm):
    """Form for students to cancel their leave applications"""
    reason = TextAreaField('Reason for Cancellation',
                         validators=[DataRequired(), Length(max=1000)],
                         render_kw={"class": "form-control",
                                  "rows": 4,
                                  "placeholder": "Please provide a reason for cancelling this leave application"})
    
    submit = SubmitField('Cancel Leave Application',
                       render_kw={"class": "btn btn-danger"})


class EditProfileForm(FlaskForm):
    """Form for students to edit their profile"""
    first_name = StringField('First Name',
                           validators=[DataRequired(), Length(max=50)],
                           render_kw={"class": "form-control",
                                    "placeholder": "First name"})
    
    last_name = StringField('Last Name',
                          validators=[DataRequired(), Length(max=50)],
                          render_kw={"class": "form-control",
                                   "placeholder": "Last name"})
    
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"class": "form-control",
                                "placeholder": "Email address"})
    
    phone_number = StringField('Phone Number',
                             validators=[Length(max=20)],
                             render_kw={"class": "form-control",
                                      "placeholder": "Phone number"})
    
    current_password = PasswordField('Current Password',
                                   validators=[Optional(), Length(min=8)],
                                   render_kw={"class": "form-control",
                                             "placeholder": "Enter current password to change it"})
    
    new_password = PasswordField('New Password',
                               validators=[Optional(), Length(min=8)],
                               render_kw={"class": "form-control",
                                        "placeholder": "New password"})
    
    confirm_password = PasswordField('Confirm New Password',
                                   validators=[EqualTo('new_password', 
                                                    message='Passwords must match')],
                                   render_kw={"class": "form-control",
                                             "placeholder": "Confirm new password"})
    
    profile_picture = FileField('Profile Picture',
                              validators=[
                                  Optional(),
                                  FileAllowed(['jpg', 'jpeg', 'png'], 'Only images are allowed')
                              ],
                              render_kw={"class": "form-control-file"})
    
    submit = SubmitField('Update Profile',
                       render_kw={"class": "btn btn-primary"})
    
    def __init__(self, user, *args, **kwargs):
        super(EditProfileForm, self).__init__(*args, **kwargs)
        self.user = user
    
    def validate_email(self, field):
        """Check if email is already in use by another user"""
        if field.data != self.user.email:
            from app.models import User
            if User.query.filter_by(email=field.data).first() is not None:
                raise ValidationError('Email already registered.')
    
    def validate_current_password(self, field):
        """Validate current password if changing password"""
        if self.new_password.data and not self.user.check_password(field.data):
            raise ValidationError('Current password is incorrect')


class ContactForm(FlaskForm):
    """Form for students to contact faculty/administration"""
    subject = StringField('Subject',
                        validators=[DataRequired(), Length(max=200)],
                        render_kw={"class": "form-control",
                                 "placeholder": "Subject"})
    
    message = TextAreaField('Message',
                          validators=[DataRequired(), Length(max=2000)],
                          render_kw={"class": "form-control",
                                   "rows": 6,
                                   "placeholder": "Type your message here..."})
    
    attachment = FileField('Attachment',
                         validators=[
                             Optional(),
                             FileAllowed(['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'], 
                                       'Only documents and images are allowed')
                         ],
                         render_kw={"class": "form-control-file"})
    
    submit = SubmitField('Send Message',
                       render_kw={"class": "btn btn-primary"})


class FeedbackForm(FlaskForm):
    """Form for students to submit feedback about the system"""
    feedback_type = SelectField('Feedback Type',
                              choices=[
                                  ('general', 'General Feedback'),
                                  ('bug', 'Bug Report'),
                                  ('suggestion', 'Suggestion'),
                                  ('other', 'Other')
                              ],
                              validators=[DataRequired()],
                              render_kw={"class": "form-control"})
    
    message = TextAreaField('Your Feedback',
                          validators=[DataRequired(), Length(max=2000)],
                          render_kw={"class": "form-control",
                                   "rows": 6,
                                   "placeholder": "Please provide your feedback here..."})
    
    contact_me = BooleanField('Contact me about this feedback',
                            default=False,
                            render_kw={"class": "form-check-input"})
    
    submit = SubmitField('Submit Feedback',
                       render_kw={"class": "btn btn-primary"})
