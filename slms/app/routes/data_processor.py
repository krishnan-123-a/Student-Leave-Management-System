from flask import Blueprint, render_template, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app.forms.data_input import DataInputForm
import json
from datetime import datetime

# Create blueprint
data_processor = Blueprint('data_processor', __name__)

@data_processor.route('/data/input', methods=['GET', 'POST'])
@login_required
def data_input():
    """Handle data input and report generation"""
    form = DataInputForm()
    
    if form.validate_on_submit():
        try:
            # Process the form data
            data = {
                'title': form.title.data,
                'description': form.description.data,
                'data_type': form.data_type.data,
                'value': form.value.data,
                'timestamp': datetime.utcnow().isoformat(),
                'user_id': current_user.id,
                'username': current_user.username
            }
            
            # Generate report based on input
            report = generate_report(data)
            
            flash('Report generated successfully!', 'success')
            return render_template('data/report.html', 
                                report=report,
                                data=data)
            
        except Exception as e:
            flash(f'Error processing data: {str(e)}', 'danger')
    
    return render_template('data/input.html', form=form)

def generate_report(data):
    """Generate a report based on the input data"""
    report = {
        'title': f"Report for {data['title']}",
        'generated_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
        'analysis': {}
    }
    
    # Simple analysis based on data type
    if data['data_type'] == 'number':
        try:
            value = float(data['value'])
            report['analysis']['type'] = 'Numeric Analysis'
            report['analysis']['is_even'] = value % 2 == 0
            report['analysis']['square'] = value ** 2
            report['analysis']['square_root'] = round(value ** 0.5, 2)
        except ValueError:
            report['analysis']['error'] = 'Invalid number format'
    
    elif data['data_type'] == 'text':
        text = data['value']
        report['analysis']['type'] = 'Text Analysis'
        report['analysis']['length'] = len(text)
        report['analysis']['word_count'] = len(text.split())
        report['analysis']['is_uppercase'] = text.isupper()
    
    elif data['data_type'] == 'date':
        try:
            date = datetime.fromisoformat(data['value'])
            today = datetime.utcnow()
            delta = date - today
            report['analysis']['type'] = 'Date Analysis'
            report['analysis']['day_of_week'] = date.strftime('%A')
            report['analysis']['days_until'] = delta.days
            report['analysis']['is_future'] = delta.days > 0
        except ValueError:
            report['analysis']['error'] = 'Invalid date format. Use YYYY-MM-DD'
    
    return report
