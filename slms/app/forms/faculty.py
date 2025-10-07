from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, BooleanField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length, Optional, ValidationError
from flask_wtf.file import FileField, FileAllowed
from app.models import Leave, LeaveStatus, LeaveType, User, Student, Course
from datetime import date, timedelta

class ProcessLeaveForm(FlaskForm):
    """Form for faculty to approve/reject leave applications"""
    action = HiddenField('Action', 
                        validators=[DataRequired()],
                        render_kw={"id": "action-field"})
    
    comments = TextAreaField('Comments',
                           validators=[Optional(), Length(max=1000)],
                           render_kw={"class": "form-control",
                                    "rows": 4,
                                    "placeholder": "Enter your comments (optional)"})
    
    submit_approve = SubmitField('Approve',
                               render_kw={"class": "btn btn-success me-2",
                                        "onclick": "document.getElementById('action-field').value='approve';"})
    
    submit_reject = SubmitField('Reject',
                              render_kw={"class": "btn btn-danger",
                                       "onclick": "document.getElementById('action-field').value='reject';"})


class LeaveFilterForm(FlaskForm):
    """Form for filtering leave applications"""
    status = SelectField('Status',
                       choices=[
                           ('', 'All Statuses'),
                           (LeaveStatus.PENDING.value, 'Pending'),
                           (LeaveStatus.APPROVED.value, 'Approved'),
                           (LeaveStatus.REJECTED.value, 'Rejected'),
                           (LeaveStatus.CANCELLED.value, 'Cancelled')
                       ],
                       validators=[Optional()],
                       render_kw={"class": "form-select"})
    
    leave_type = SelectField('Leave Type',
                           choices=[('', 'All Types')] + 
                                   [(t.value, t.value.replace('_', ' ').title()) 
                                    for t in LeaveType],
                           validators=[Optional()],
                           render_kw={"class": "form-select"})
    
    student_id = StringField('Student ID/Name',
                           validators=[Optional()],
                           render_kw={"class": "form-control",
                                    "placeholder": "Search by ID or name"})
    
    start_date = DateField('From Date',
                         validators=[Optional()],
                         format='%Y-%m-%d',
                         render_kw={"class": "form-control datepicker",
                                  "placeholder": "YYYY-MM-DD"})
    
    end_date = DateField('To Date',
                       validators=[Optional()],
                       format='%Y-%m-%d',
                       render_kw={"class": "form-control datepicker",
                                "placeholder": "YYYY-MM-DD"})
    
    submit = SubmitField('Apply Filters',
                       render_kw={"class": "btn btn-primary"})
    
    reset = SubmitField('Reset',
                      render_kw={"class": "btn btn-outline-secondary"})
    
    def validate_end_date(self, field):
        """Validate that end date is not before start date"""
        if self.start_date.data and field.data and field.data < self.start_date.data:
            raise ValidationError('End date must be after start date')


class SendMessageForm(FlaskForm):
    """Form for faculty to send messages to students"""
    recipient_type = SelectField('Recipient',
                               choices=[
                                   ('all', 'All Students in Department'),
                                   ('single', 'Specific Student')
                               ],
                               default='all',
                               render_kw={"class": "form-select",
                                        "onchange": "toggleRecipientField()"})
    
    recipient_id = SelectField('Select Student',
                             coerce=int,
                             validators=[Optional()],
                             render_kw={"class": "form-select",
                                      "style": "display: none;"})
    
    subject = StringField('Subject',
                        validators=[DataRequired(), Length(max=200)],
                        render_kw={"class": "form-control",
                                 "placeholder": "Message subject"})
    
    message = TextAreaField('Message',
                          validators=[DataRequired(), Length(max=5000)],
                          render_kw={"class": "form-control",
                                   "rows": 6,
                                   "placeholder": "Type your message here..."})
    
    attachment = FileField('Attachment',
                         validators=[
                             Optional(),
                             FileAllowed(['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'], 
                                       'Only documents and images are allowed')
                         ],
                         render_kw={"class": "form-control"})
    
    send_email = BooleanField('Send as email',
                            default=True,
                            render_kw={"class": "form-check-input"})
    
    submit = SubmitField('Send Message',
                       render_kw={"class": "btn btn-primary"})
    
    def __init__(self, department_id, *args, **kwargs):
        super(SendMessageForm, self).__init__(*args, **kwargs)
        # Populate students in the department
        self.recipient_id.choices = [
            (s.user.id, f"{s.user.get_full_name()} ({s.user.email})") 
            for s in Student.query
                .join(User)
                .join(Course)
                .filter(Course.department_id == department_id)
                .order_by(User.last_name, User.first_name)
                .all()
        ]


class AttendanceForm(FlaskForm):
    """Form for faculty to mark student attendance"""
    date = DateField('Date',
                    validators=[DataRequired()],
                    default=date.today,
                    format='%Y-%m-%d',
                    render_kw={"class": "form-control datepicker"})
    
    course_id = SelectField('Course',
                          coerce=int,
                          validators=[DataRequired()],
                          render_kw={"class": "form-select"})
    
    submit = SubmitField('Load Students',
                       render_kw={"class": "btn btn-primary"})
    
    def __init__(self, faculty_id, *args, **kwargs):
        super(AttendanceForm, self).__init__(*args, **kwargs)
        # Populate courses taught by the faculty
        from app.models import FacultyCourse
        self.course_id.choices = [
            (fc.course.id, f"{fc.course.code} - {fc.course.name}") 
            for fc in FacultyCourse.query
                .join(Course)
                .filter(FacultyCourse.faculty_id == faculty_id)
                .order_by(Course.code)
                .all()
        ]


class StudentAttendanceForm(FlaskForm):
    """Form for individual student attendance"""
    student_id = HiddenField()
    status = SelectField('Status',
                       choices=[
                           ('present', 'Present'),
                           ('absent', 'Absent'),
                           ('late', 'Late'),
                           ('excused', 'Excused')
                       ],
                       default='present',
                       render_kw={"class": "form-select form-select-sm"})
    
    notes = StringField('Notes',
                       validators=[Optional(), Length(max=200)],
                       render_kw={"class": "form-control form-control-sm",
                                "placeholder": "Notes"})


class BulkAttendanceForm(FlaskForm):
    """Form for submitting bulk attendance"""
    submit = SubmitField('Save Attendance',
                       render_kw={"class": "btn btn-success"})


class GenerateReportForm(FlaskForm):
    """Form for generating reports"""
    report_type = SelectField('Report Type',
                            choices=[
                                ('attendance', 'Attendance Report'),
                                ('leaves', 'Leave Applications'),
                                ('student', 'Student Leave History'),
                                ('department', 'Department Leave Summary')
                            ],
                            validators=[DataRequired()],
                            render_kw={"class": "form-select"})
    
    format = SelectField('Format',
                       choices=[
                           ('pdf', 'PDF'),
                           ('excel', 'Excel'),
                           ('csv', 'CSV')
                       ],
                       default='pdf',
                       render_kw={"class": "form-select"})
    
    start_date = DateField('Start Date',
                         validators=[Optional()],
                         format='%Y-%m-%d',
                         render_kw={"class": "form-control datepicker",
                                  "placeholder": "Start date"})
    
    end_date = DateField('End Date',
                       validators=[Optional()],
                       format='%Y-%m-%d',
                       render_kw={"class": "form-control datepicker",
                                "placeholder": "End date"})
    
    student_id = SelectField('Student',
                           coerce=int,
                           validators=[Optional()],
                           render_kw={"class": "form-select"})
    
    course_id = SelectField('Course',
                          coerce=int,
                          validators=[Optional()],
                          render_kw={"class": "form-select"})
    
    include_details = BooleanField('Include detailed records',
                                 default=True,
                                 render_kw={"class": "form-check-input"})
    
    submit = SubmitField('Generate Report',
                       render_kw={"class": "btn btn-primary"})
    
    def __init__(self, faculty_id, *args, **kwargs):
        super(GenerateReportForm, self).__init__(*args, **kwargs)
        # Populate students and courses
        from app.models import FacultyCourse
        
        # Get courses taught by the faculty
        self.course_id.choices = [
            (fc.course.id, f"{fc.course.code} - {fc.course.name}") 
            for fc in FacultyCourse.query
                .join(Course)
                .filter(FacultyCourse.faculty_id == faculty_id)
                .order_by(Course.code)
                .all()
        ]
        
        # Get students in the faculty's department
        faculty = Faculty.query.get_or_404(faculty_id)
        self.student_id.choices = [
            (s.user.id, f"{s.user.get_full_name()} ({s.user.email})") 
            for s in Student.query
                .join(User)
                .join(Course)
                .filter(Course.department_id == faculty.department_id)
                .order_by(User.last_name, User.first_name)
                .all()
        ]
    
    def validate(self, **kwargs):
        """Custom validation for the form"""
        if not super(GenerateReportForm, self).validate():
            return False
            
        # Validate date range if both dates are provided
        if self.start_date.data and self.end_date.data:
            if self.end_date.data < self.start_date.data:
                self.end_date.errors.append('End date must be after start date')
                return False
        
        return True
