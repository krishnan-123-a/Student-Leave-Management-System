from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, date, timedelta
import os
from app import db
from app.models import Leave, Notification, LeaveType, LeaveStatus, LeaveBalance
from app.forms.student import LeaveApplicationForm, EditProfileForm
from app.utils.decorators import student_required
from app.utils.email import send_leave_notification

# Create student blueprint
student = Blueprint('student', __name__)

@student.before_request
@login_required
@student_required
def before_request():
    """Ensure user is a student for all student routes"""
    pass

@student.route('/dashboard')
def dashboard():
    """Student dashboard with leave summary and recent activities"""
    # Get leave statistics
    leave_stats = {
        'total': Leave.query.filter_by(user_id=current_user.id).count(),
        'pending': Leave.query.filter_by(user_id=current_user.id, status=LeaveStatus.PENDING).count(),
        'approved': Leave.query.filter_by(user_id=current_user.id, status=LeaveStatus.APPROVED).count(),
        'rejected': Leave.query.filter_by(user_id=current_user.id, status=LeaveStatus.REJECTED).count(),
    }
    
    # Get recent leave applications
    recent_leaves = Leave.query.filter_by(user_id=current_user.id)\
        .order_by(Leave.created_at.desc())\
        .limit(5).all()
    
    # Get leave balances
    leave_balances = {}
    for leave_type in LeaveType:
        balance = LeaveBalance.get_or_create(current_user.id, leave_type)
        leave_balances[leave_type.value] = {
            'total': balance.total_days,
            'used': balance.used_days,
            'remaining': balance.remaining_days
        }
    
    return render_template('student/dashboard.html',
                         title='Student Dashboard',
                         leave_stats=leave_stats,
                         recent_leaves=recent_leaves,
                         leave_balances=leave_balances)

@student.route('/leaves')
def leaves():
    """View all leave applications with filtering and pagination"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    leave_type = request.args.get('type', '')
    
    # Build query
    query = Leave.query.filter_by(user_id=current_user.id)
    
    # Apply filters
    if status:
        query = query.filter(Leave.status == status)
    
    if leave_type:
        query = query.filter(Leave.leave_type == leave_type)
    
    # Order and paginate
    leaves = query.order_by(Leave.created_at.desc())\
        .paginate(page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False)
    
    # Get leave balances for the filter
    leave_balances = {}
    for lt in LeaveType:
        balance = LeaveBalance.get_or_create(current_user.id, lt)
        leave_balances[lt.value] = balance.remaining_days
    
    return render_template('student/leaves.html',
                         title='My Leave Applications',
                         leaves=leaves,
                         status=status,
                         leave_type=leave_type,
                         leave_balances=leave_balances)

@student.route('/leaves/apply', methods=['GET', 'POST'])
def apply_leave():
    """Apply for a new leave"""
    form = LeaveApplicationForm()
    
    # Set default start date to tomorrow
    form.start_date.data = date.today() + timedelta(days=1)
    
    if form.validate_on_submit():
        try:
            # Calculate duration
            duration = (form.end_date.data - form.start_date.data).days + 1
            
            # Check leave balance
            balance = LeaveBalance.get_or_create(current_user.id, form.leave_type.data)
            if balance.remaining_days < duration:
                flash(f'Insufficient {form.leave_type.data.replace("_", " ").title()} balance. You have {balance.remaining_days} days remaining.', 'warning')
                return render_template('student/apply_leave.html', title='Apply for Leave', form=form)
            
            # Handle file upload
            document_path = None
            if form.document.data:
                file = form.document.data
                filename = secure_filename(file.filename)
                upload_folder = current_app.config['UPLOAD_FOLDER']
                
                # Create uploads directory if it doesn't exist
                os.makedirs(upload_folder, exist_ok=True)
                
                # Save file with timestamp to avoid conflicts
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{current_user.id}_{timestamp}_{filename}"
                filepath = os.path.join(upload_folder, filename)
                file.save(filepath)
                document_path = f"uploads/{filename}"
            
            # Create leave application
            leave = Leave(
                user_id=current_user.id,
                leave_type=form.leave_type.data,
                start_date=form.start_date.data,
                end_date=form.end_date.data,
                reason=form.reason.data,
                document_path=document_path,
                status=LeaveStatus.PENDING
            )
            
            db.session.add(leave)
            db.session.commit()
            
            # Send notification to faculty
            send_leave_notification(leave)
            
            flash('Your leave application has been submitted successfully!', 'success')
            return redirect(url_for('student.leaves'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error applying leave: {str(e)}")
            flash('An error occurred while submitting your leave application. Please try again.', 'danger')
    
    return render_template('student/apply_leave.html',
                         title='Apply for Leave',
                         form=form)

@student.route('/leaves/<int:leave_id>')
def view_leave(leave_id):
    """View leave application details"""
    leave = Leave.query.get_or_404(leave_id)
    
    # Ensure the user can only view their own leaves
    if leave.user_id != current_user.id and not current_user.is_admin() and not current_user.is_faculty():
        abort(403)
    
    return render_template('student/view_leave.html',
                         title='Leave Details',
                         leave=leave)

@student.route('/leaves/<int:leave_id>/cancel', methods=['POST'])
def cancel_leave(leave_id):
    """Cancel a leave application"""
    leave = Leave.query.get_or_404(leave_id)
    
    # Ensure the user can only cancel their own leaves
    if leave.user_id != current_user.id:
        abort(403)
    
    if not leave.is_cancellable():
        flash('This leave application cannot be cancelled.', 'warning')
        return redirect(url_for('student.leaves'))
    
    try:
        # Update leave status
        leave.status = LeaveStatus.CANCELLED
        db.session.commit()
        
        # Send notification to faculty
        send_leave_notification(leave, 'cancelled')
        
        flash('Your leave application has been cancelled.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error cancelling leave: {str(e)}")
        flash('An error occurred while cancelling your leave application.', 'danger')
    
    return redirect(url_for('student.leaves'))

@student.route('/profile', methods=['GET', 'POST'])
def profile():
    """View and edit student profile"""
    form = EditProfileForm(obj=current_user)
    
    if form.validate_on_submit():
        try:
            # Update user details
            current_user.first_name = form.first_name.data
            current_user.last_name = form.last_name.data
            current_user.phone_number = form.phone_number.data
            
            # Handle profile picture upload
            if form.profile_picture.data:
                file = form.profile_picture.data
                if file:
                    filename = secure_filename(file.filename)
                    upload_folder = os.path.join(current_app.static_folder, 'uploads', 'profiles')
                    
                    # Create uploads directory if it doesn't exist
                    os.makedirs(upload_folder, exist_ok=True)
                    
                    # Delete old profile picture if it exists and is not the default
                    if current_user.profile_image and current_user.profile_image != 'default.jpg':
                        try:
                            old_file = os.path.join(upload_folder, current_user.profile_image)
                            if os.path.exists(old_file):
                                os.remove(old_file)
                        except Exception as e:
                            current_app.logger.error(f"Error deleting old profile picture: {str(e)}")
                    
                    # Save new profile picture with user ID as filename
                    _, ext = os.path.splitext(filename)
                    new_filename = f"user_{current_user.id}{ext}"
                    filepath = os.path.join(upload_folder, new_filename)
                    file.save(filepath)
                    
                    # Update user's profile image path
                    current_user.profile_image = f"uploads/profiles/{new_filename}"
            
            db.session.commit()
            flash('Your profile has been updated!', 'success')
            return redirect(url_for('student.profile'))
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error updating profile: {str(e)}")
            flash('An error occurred while updating your profile. Please try again.', 'danger')
    
    # Set form data from user object
    elif request.method == 'GET':
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.phone_number.data = current_user.phone_number
    
    return render_template('student/profile.html',
                         title='My Profile',
                         form=form)

@student.route('/leave-balance')
def leave_balance():
    """View leave balance"""
    # Get or create leave balances for all leave types
    leave_balances = {}
    for leave_type in LeaveType:
        balance = LeaveBalance.get_or_create(current_user.id, leave_type)
        leave_balances[leave_type] = {
            'total': balance.total_days,
            'used': balance.used_days,
            'remaining': balance.remaining_days,
            'description': leave_type.value.replace('_', ' ').title()
        }
    
    return render_template('student/leave_balance.html',
                         title='My Leave Balance',
                         leave_balances=leave_balances)

@student.route('/documents/<path:filename>')
def download_document(filename):
    """Download a document"""
    # Ensure the file exists and the user has permission to access it
    upload_folder = os.path.join(current_app.static_folder, 'uploads')
    filepath = os.path.join(upload_folder, filename)
    
    if not os.path.isfile(filepath):
        abort(404)
    
    # For security, verify the user has permission to access this file
    # This is a basic check - you might need to enhance it based on your requirements
    if not (current_user.is_admin() or 
            current_user.is_faculty() or 
            (current_user.is_student() and 
             Leave.query.filter(Leave.document_path.like(f'%{filename}'), 
                               Leave.user_id == current_user.id).first())):
        abort(403)
    
    return send_from_directory(upload_folder, filename, as_attachment=True)

@student.route('/calendar')
def calendar():
    """View leave calendar"""
    # Get all approved leaves for the student
    leaves = Leave.query.filter(
        Leave.user_id == current_user.id,
        Leave.status == LeaveStatus.APPROVED
    ).all()
    
    # Format leaves for FullCalendar
    events = []
    for leave in leaves:
        events.append({
            'title': f"{leave.leave_type.value.replace('_', ' ').title()}",
            'start': leave.start_date.isoformat(),
            'end': (leave.end_date + timedelta(days=1)).isoformat(),  # Add 1 day to include end date
            'color': '#28a745',  # Green for approved leaves
            'url': url_for('student.view_leave', leave_id=leave.id)
        })
    
    return render_template('student/calendar.html',
                         title='My Leave Calendar',
                         events=events)
