from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Notification

# Create main blueprint
main = Blueprint('main', __name__)

@main.route('/')
def index():
    """Home page"""
    return render_template('index.html', title='Home')

@main.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('profile.html', title='My Profile')

@main.route('/notifications')
@login_required
def notifications():
    """View all notifications"""
    page = request.args.get('page', 1, type=int)
    notifications = Notification.query.filter_by(recipient_id=current_user.id)\
        .order_by(Notification.created_at.desc())\
        .paginate(page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False)
    
    return render_template('notifications.html', 
                         title='Notifications', 
                         notifications=notifications)

@main.route('/notifications/read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    notification = Notification.query.get_or_404(notification_id)
    
    if notification.recipient_id != current_user.id:
        abort(403)
    
    notification.mark_as_read()
    db.session.commit()
    
    return '', 204

@main.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_notifications_read():
    """Mark all notifications as read"""
    Notification.query.filter_by(
        recipient_id=current_user.id,
        status='unread'
    ).update({'status': 'read'})
    
    db.session.commit()
    return '', 204

@main.route('/help')
def help():
    """Help and support page"""
    return render_template('help.html', title='Help & Support')

@main.route('/about')
def about():
    """About page"""
    return render_template('about.html', title='About Us')
