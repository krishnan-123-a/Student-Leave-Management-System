from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, date, timedelta
from sqlalchemy import or_, and_
import os
from app import db
from app.models import Leave, Notification, LeaveStatus, User, Student, Faculty, Department, Course
from app.forms.faculty import ProcessLeaveForm, LeaveFilterForm, SendMessageForm
from app.utils.decorators import faculty_required
from app.utils.email import send_leave_notification, send_email

# Create faculty blueprint
faculty = Blueprint('faculty', __name__)

@faculty.before_request
@login_required
@faculty_required
def before_request():
    """Ensure user is a faculty member for all faculty routes"""
    pass

@faculty.route('/dashboard')
def dashboard():
    """Faculty dashboard with pending leaves and statistics"""
    # Get pending leave applications for the faculty's department
    pending_leaves = Leave.query\
        .join(User)\n        .join(Student, Student.user_id == User.id, isouter=True)\
        .join(Course, Course.id == Student.course_id, isouter=True)\
        .filter(
            Leave.status == LeaveStatus.PENDING,
            Course.department_id == current_user.faculty_profile.department_id
        )\
        .order_by(Leave.created_at.desc())\
        .limit(5).all()
    
    # Get leave statistics
    stats = {
        'pending': Leave.query\
            .join(User)\
            .join(Student, Student.user_id == User.id, isouter=True)\
            .join(Course, Course.id == Student.course_id, isouter=True)\
            .filter(
                Leave.status == LeaveStatus.PENDING,
                Course.department_id == current_user.faculty_profile.department_id
            )\
            .count(),
        'approved': Leave.query\
            .join(User)\
            .join(Student, Student.user_id == User.id, isouter=True)\
            .join(Course, Course.id == Student.course_id, isouter=True)\
            .filter(
                Leave.status == LeaveStatus.APPROVED,
                Course.department_id == current_user.faculty_profile.department_id,
                Leave.approver_id == current_user.id
            )\
            .count(),
        'rejected': Leave.query\
            .join(User)\
            .join(Student, Student.user_id == User.id, isouter=True)\
            .join(Course, Course.id == Student.course_id, isouter=True)\
            .filter(
                Leave.status == LeaveStatus.REJECTED,
                Course.department_id == current_user.faculty_profile.department_id,
                Leave.approver_id == current_user.id
            )\
            .count(),
    }
    
    # Get recent activities
    recent_actions = Leave.query\
        .filter(
            Leave.approver_id == current_user.id,
            Leave.status.in_([LeaveStatus.APPROVED, LeaveStatus.REJECTED])
        )\
        .order_by(Leave.updated_at.desc())\
        .limit(5).all()
    
    return render_template('faculty/dashboard.html',
                         title='Faculty Dashboard',
                         pending_leaves=pending_leaves,
                         stats=stats,
                         recent_actions=recent_actions)

@faculty.route('/leaves')
def leaves():
    """View all leave applications with filtering"""
    form = LeaveFilterForm()
    
    # Set default values
    status = request.args.get('status', '')
    leave_type = request.args.get('leave_type', '')
    student_id = request.args.get('student_id', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # Build query
    query = Leave.query\
        .join(User)\
        .join(Student, Student.user_id == User.id, isouter=True)\
        .join(Course, Course.id == Student.course_id, isouter=True)\
        .filter(Course.department_id == current_user.faculty_profile.department_id)
    
    # Apply filters
    if status:
        form.status.data = status
        query = query.filter(Leave.status == status)
    
    if leave_type:
        form.leave_type.data = leave_type
        query = query.filter(Leave.leave_type == leave_type)
    
    if student_id:
        form.student_id.data = student_id
        query = query.filter(
            or_(
                User.student_id.ilike(f'%{student_id}%'),
                User.first_name.ilike(f'%{student_id}%'),
                User.last_name.ilike(f'%{student_id}%')
            )
        )
    
    if start_date:
        form.start_date.data = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Leave.start_date >= start_date)
    
    if end_date:
        form.end_date.data = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Leave.end_date <= end_date)
    
    # Order and paginate
    page = request.args.get('page', 1, type=int)
    leaves = query.order_by(Leave.created_at.desc())\
        .paginate(page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False)
    
    return render_template('faculty/leaves.html',
                         title='Leave Applications',
                         leaves=leaves,
                         form=form)

@faculty.route('/leaves/<int:leave_id>', methods=['GET', 'POST'])
def view_leave(leave_id):
    """View and process a leave application"""
    leave = Leave.query.get_or_404(leave_id)
    
    # Ensure the faculty can only view leaves from their department
    if not is_leave_in_faculty_department(leave, current_user):
        abort(403)
    
    form = ProcessLeaveForm()
    
    if form.validate_on_submit():
        try:
            # Update leave status
            if form.action.data == 'approve':
                leave.approve(current_user, form.comments.data)
                flash('Leave application has been approved.', 'success')
                
                # Send notification to student
                send_leave_notification(leave, 'approved')
                
            elif form.action.data == 'reject':
                leave.reject(current_user, form.comments.data)
                flash('Leave application has been rejected.', 'success')
                
                # Send notification to student
                send_leave_notification(leave, 'rejected')
            
            db.session.commit()
            return redirect(url_for('faculty.leaves'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error processing leave: {str(e)}")
            flash('An error occurred while processing the leave application.', 'danger')
    
    return render_template('faculty/view_leave.html',
                         title='Leave Details',
                         leave=leave,
                         form=form)

def is_leave_in_faculty_department(leave, faculty_user):
    """Check if a leave application is from a student in the faculty's department"""
    if not faculty_user.faculty_profile:
        return False
    
    student = Student.query.filter_by(user_id=leave.user_id).first()
    if not student:
        return False
    
    course = Course.query.get(student.course_id)
    if not course:
        return False
    
    return course.department_id == faculty_user.faculty_profile.department_id

@faculty.route('/students')
def students():
    """View all students in the faculty's department"""
    # Get students in the faculty's department
    students = User.query\
        .join(Student)\
        .join(Course)\
        .filter(Course.department_id == current_user.faculty_profile.department_id)\
        .order_by(User.last_name, User.first_name)\
        .all()
    
    return render_template('faculty/students.html',
                         title='Students',
                         students=students)

@faculty.route('/students/<int:student_id>')
def view_student(student_id):
    """View student details and leave history"""
    # Get student
    student = User.query.get_or_404(student_id)
    
    # Ensure the student is in the faculty's department
    student_dept = Student.query\
        .join(Course)\
        .filter(
            Student.user_id == student_id,
            Course.department_id == current_user.faculty_profile.department_id
        )\
        .first()
    
    if not student_dept:
        abort(403)
    
    # Get leave history
    leaves = Leave.query\
        .filter_by(user_id=student_id)\
        .order_by(Leave.created_at.desc())\
        .all()
    
    # Get leave balances
    from app.models.leave import LeaveBalance, LeaveType
    leave_balances = {}
    for leave_type in LeaveType:
        balance = LeaveBalance.get_or_create(student_id, leave_type)
        leave_balances[leave_type.value] = {
            'total': balance.total_days,
            'used': balance.used_days,
            'remaining': balance.remaining_days
        }
    
    return render_template('faculty/student_details.html',
                         title=f'Student: {student.get_full_name()}',
                         student=student,
                         leaves=leaves,
                         leave_balances=leave_balances)

@faculty.route('/message', methods=['GET', 'POST'])
def send_message():
    """Send a message to a student or group of students"""
    form = SendMessageForm()
    
    # Set recipient choices (students in faculty's department)
    students = User.query\
        .join(Student)\
        .join(Course)\
        .filter(Course.department_id == current_user.faculty_profile.department_id)\
        .order_by(User.last_name, User.first_name)\
        .all()
    
    form.recipient_id.choices = [
        (str(user.id), f"{user.get_full_name()} ({user.email})") 
        for user in students
    ]
    
    if form.validate_on_submit():
        try:
            # Get recipient(s)
            if form.recipient_type.data == 'all':
                recipients = students
            else:
                recipients = [User.query.get(int(form.recipient_id.data))]
            
            # Send message to each recipient
            for recipient in recipients:
                send_email(
                    subject=form.subject.data,
                    recipients=[recipient.email],
                    text_body=form.message.data,
                    html_body=f"""
                    <h1>{form.subject.data}</h1>
                    <p>{form.message.data}</p>
                    <p>--</p>
                    <p>This is an automated message from the Student Leave Management System.</p>
                    <p>Please do not reply to this email.</p>
                    """
                )
            
            flash('Message sent successfully!', 'success')
            return redirect(url_for('faculty.dashboard'))
            
        except Exception as e:
            current_app.logger.error(f"Error sending message: {str(e)}")
            flash('An error occurred while sending the message. Please try again.', 'danger')
    
    return render_template('faculty/send_message.html',
                         title='Send Message',
                         form=form)

@faculty.route('/reports/attendance')
def attendance_report():
    """Generate attendance reports"""
    # Get filter parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    course_id = request.args.get('course_id', type=int)
    
    # Get courses in faculty's department
    courses = Course.query\
        .filter_by(department_id=current_user.faculty_profile.department_id)\
        .order_by(Course.code)\
        .all()
    
    # Build query for students
    query = User.query\
        .join(Student)\
        .join(Course)\
        .filter(Course.department_id == current_user.faculty_profile.department_id)
    
    if course_id:
        query = query.filter(Student.course_id == course_id)
    
    students = query.order_by(User.last_name, User.first_name).all()
    
    # Get attendance data for each student
    attendance_data = []
    for student in students:
        # Get approved leaves within date range
        leaves_query = Leave.query.filter(
            Leave.user_id == student.id,
            Leave.status == LeaveStatus.APPROVED
        )
        
        if start_date:
            leaves_query = leaves_query.filter(Leave.start_date >= start_date)
        if end_date:
            leaves_query = leaves_query.filter(Leave.end_date <= end_date)
        
        leaves = leaves_query.all()
        
        # Calculate total leave days
        total_leave_days = sum((leave.end_date - leave.start_date).days + 1 for leave in leaves)
        
        attendance_data.append({
            'student': student,
            'leaves': leaves,
            'total_leave_days': total_leave_days
        })
    
    return render_template('faculty/attendance_report.html',
                         title='Attendance Report',
                         attendance_data=attendance_data,
                         courses=courses,
                         start_date=start_date,
                         end_date=end_date,
                         selected_course_id=course_id)
