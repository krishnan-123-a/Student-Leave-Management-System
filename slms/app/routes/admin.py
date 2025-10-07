from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort
from flask_login import login_required, current_user
from sqlalchemy import or_
from app import db
from app.models import User, Role, Department, Course, Student, Faculty, Leave, Notification
from app.forms.admin import (
    CreateUserForm, EditUserForm, CreateDepartmentForm, CreateCourseForm,
    AssignFacultyForm, BulkUploadForm
)
from app.utils.decorators import admin_required
from werkzeug.utils import secure_filename
import os
import csv
from datetime import datetime

# Create admin blueprint
admin = Blueprint('admin', __name__)

@admin.before_request
@login_required
@admin_required
def before_request():
    """Ensure user is admin for all admin routes"""
    pass

@admin.route('/dashboard')
def dashboard():
    """Admin dashboard with statistics"""
    # Get counts for dashboard
    stats = {
        'total_students': User.query.join(User.roles).filter(Role.name == 'student').count(),
        'total_faculty': User.query.join(User.roles).filter(Role.name == 'faculty').count(),
        'pending_leaves': Leave.query.filter_by(status='pending').count(),
        'approved_leaves': Leave.query.filter_by(status='approved').count(),
        'rejected_leaves': Leave.query.filter_by(status='rejected').count(),
        'total_departments': Department.query.count(),
        'total_courses': Course.query.count()
    }
    
    # Recent activities
    recent_leaves = Leave.query.order_by(Leave.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                         title='Admin Dashboard',
                         stats=stats,
                         recent_leaves=recent_leaves,
                         recent_users=recent_users)

# User Management
@admin.route('/users')
def users():
    """List all users with pagination"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    role = request.args.get('role', '')
    
    query = User.query
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                User.username.ilike(search_term),
                User.email.ilike(search_term),
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term)
            )
        )
    
    # Apply role filter
    if role:
        query = query.join(User.roles).filter(Role.name == role)
    
    # Order and paginate
    users = query.order_by(User.created_at.desc())\
        .paginate(page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False)
    
    return render_template('admin/users.html', 
                         title='Manage Users',
                         users=users,
                         search=search,
                         role=role)

@admin.route('/users/create', methods=['GET', 'POST'])
def create_user():
    """Create a new user"""
    form = CreateUserForm()
    
    if form.validate_on_submit():
        try:
            user = User(
                username=form.username.data,
                email=form.email.data,
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                phone_number=form.phone_number.data,
                is_active=form.is_active.data
            )
            
            # Set password if provided
            if form.password.data:
                user.password = form.password.data
            
            # Add roles
            for role_name in form.roles.data:
                role = Role.query.filter_by(name=role_name).first()
                if role:
                    user.roles.append(role)
            
            db.session.add(user)
            db.session.commit()
            
            flash('User created successfully!', 'success')
            return redirect(url_for('admin.users'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating user: {str(e)}', 'danger')
    
    return render_template('admin/user_form.html', 
                         title='Create User',
                         form=form,
                         action=url_for('admin.create_user'))

@admin.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    """Edit an existing user"""
    user = User.query.get_or_404(user_id)
    form = EditUserForm(obj=user)
    
    if form.validate_on_submit():
        try:
            user.username = form.username.data
            user.email = form.email.data
            user.first_name = form.first_name.data
            user.last_name = form.last_name.data
            user.phone_number = form.phone_number.data
            user.is_active = form.is_active.data
            
            # Update password if provided
            if form.password.data:
                user.password = form.password.data
            
            # Update roles
            user.roles = []
            for role_name in form.roles.data:
                role = Role.query.filter_by(name=role_name).first()
                if role:
                    user.roles.append(role)
            
            db.session.commit()
            flash('User updated successfully!', 'success')
            return redirect(url_for('admin.users'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating user: {str(e)}', 'danger')
    
    return render_template('admin/user_form.html', 
                         title='Edit User',
                         form=form,
                         user=user,
                         action=url_for('admin.edit_user', user_id=user_id))

@admin.route('/users/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    """Delete a user"""
    if current_user.id == user_id:
        flash('You cannot delete your own account!', 'danger')
        return redirect(url_for('admin.users'))
    
    user = User.query.get_or_404(user_id)
    
    try:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}', 'danger')
    
    return redirect(url_for('admin.users'))

# Department Management
@admin.route('/departments')
def departments():
    """List all departments"""
    departments = Department.query.order_by(Department.name).all()
    return render_template('admin/departments.html', 
                         title='Departments',
                         departments=departments)

@admin.route('/departments/create', methods=['GET', 'POST'])
def create_department():
    """Create a new department"""
    form = CreateDepartmentForm()
    
    if form.validate_on_submit():
        try:
            department = Department(
                name=form.name.data,
                code=form.code.data,
                description=form.description.data
            )
            
            db.session.add(department)
            db.session.commit()
            
            flash('Department created successfully!', 'success')
            return redirect(url_for('admin.departments'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating department: {str(e)}', 'danger')
    
    return render_template('admin/department_form.html', 
                         title='Create Department',
                         form=form)

# Course Management
@admin.route('/courses')
def courses():
    """List all courses"""
    courses = Course.query.join(Department).order_by(Department.name, Course.code).all()
    return render_template('admin/courses.html', 
                         title='Courses',
                         courses=courses)

@admin.route('/courses/create', methods=['GET', 'POST'])
def create_course():
    """Create a new course"""
    form = CreateCourseForm()
    form.department_id.choices = [(d.id, f"{d.code} - {d.name}") 
                                for d in Department.query.order_by('code').all()]
    
    if form.validate_on_submit():
        try:
            course = Course(
                code=form.code.data,
                name=form.name.data,
                description=form.description.data,
                credits=form.credits.data,
                department_id=form.department_id.data,
                is_active=form.is_active.data
            )
            
            db.session.add(course)
            db.session.commit()
            
            flash('Course created successfully!', 'success')
            return redirect(url_for('admin.courses'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating course: {str(e)}', 'danger')
    
    return render_template('admin/course_form.html', 
                         title='Create Course',
                         form=form)

# Leave Management
@admin.route('/leaves')
def leaves():
    """List all leave applications"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    user_id = request.args.get('user_id', type=int)
    
    query = Leave.query.join(User)
    
    # Apply filters
    if status:
        query = query.filter(Leave.status == status)
    
    if user_id:
        query = query.filter(Leave.user_id == user_id)
    
    # Order and paginate
    leaves = query.order_by(Leave.created_at.desc())\
        .paginate(page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False)
    
    return render_template('admin/leaves.html', 
                         title='Leave Applications',
                         leaves=leaves,
                         status=status,
                         user_id=user_id)

# Bulk Upload
@admin.route('/bulk-upload', methods=['GET', 'POST'])
def bulk_upload():
    """Bulk upload users from CSV"""
    form = BulkUploadForm()
    
    if form.validate_on_submit():
        try:
            file = form.file.data
            filename = secure_filename(file.filename)
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Process CSV file
            with open(filepath, 'r') as f:
                csv_reader = csv.DictReader(f)
                
                for row in csv_reader:
                    # Create or update user
                    user = User.query.filter_by(email=row['email']).first()
                    
                    if not user:
                        user = User(
                            username=row['username'],
                            email=row['email'],
                            first_name=row['first_name'],
                            last_name=row['last_name'],
                            phone_number=row.get('phone_number', '')
                        )
                        
                        # Set default password (username@123)
                        user.password = f"{row['username']}@123"
                        
                        # Add to session
                        db.session.add(user)
                    
                    # Update user details
                    user.first_name = row.get('first_name', user.first_name)
                    user.last_name = row.get('last_name', user.last_name)
                    user.phone_number = row.get('phone_number', user.phone_number)
                    user.is_active = row.get('is_active', 'true').lower() in ('true', '1', 'yes')
                    
                    # Update roles
                    role_names = [r.strip() for r in row.get('roles', '').split(',') if r.strip()]
                    user.roles = []
                    
                    for role_name in role_names:
                        role = Role.query.filter_by(name=role_name).first()
                        if role:
                            user.roles.append(role)
            
            db.session.commit()
            flash('Bulk upload completed successfully!', 'success')
            return redirect(url_for('admin.users'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error processing bulk upload: {str(e)}', 'danger')
    
    return render_template('admin/bulk_upload.html', 
                         title='Bulk Upload Users',
                         form=form)

# Reports
@admin.route('/reports/leaves')
def leave_reports():
    """Generate leave reports"""
    # Get filter parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    department_id = request.args.get('department_id', type=int)
    leave_type = request.args.get('leave_type')
    
    # Build query
    query = db.session.query(
        Leave,
        User,
        Department
    ).join(
        User, User.id == Leave.user_id
    ).outerjoin(
        Student, Student.user_id == User.id
    ).outerjoin(
        Faculty, Faculty.user_id == User.id
    ).outerjoin(
        Department, or_(
            Student.course_id == Course.id,
            Faculty.department_id == Department.id
        )
    )
    
    # Apply filters
    if start_date:
        query = query.filter(Leave.start_date >= datetime.strptime(start_date, '%Y-%m-%d'))
    
    if end_date:
        query = query.filter(Leave.end_date <= datetime.strptime(end_date, '%Y-%m-%d'))
    
    if department_id:
        query = query.filter(Department.id == department_id)
    
    if leave_type:
        query = query.filter(Leave.leave_type == leave_type)
    
    # Execute query
    leaves = query.order_by(Leave.created_at.desc()).all()
    
    # Get departments for filter dropdown
    departments = Department.query.order_by(Department.name).all()
    
    return render_template('admin/leave_reports.html',
                         title='Leave Reports',
                         leaves=leaves,
                         departments=departments,
                         start_date=start_date,
                         end_date=end_date,
                         department_id=department_id,
                         leave_type=leave_type)
