from flask import render_template, request, jsonify
from app import db
from app.routes import main

@main.app_errorhandler(403)
def forbidden(error):
    """Handle 403 Forbidden errors"""
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'forbidden'})
        response.status_code = 403
        return response
    return render_template('errors/403.html', title='Forbidden'), 403

@main.app_errorhandler(404)
def page_not_found(error):
    """Handle 404 Not Found errors"""
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'not found'})
        response.status_code = 404
        return response
    return render_template('errors/404.html', title='Page Not Found'), 404

@main.app_errorhandler(500)
def internal_server_error(error):
    """Handle 500 Internal Server errors"""
    db.session.rollback()
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'internal server error'})
        response.status_code = 500
        return response
    return render_template('errors/500.html', title='Server Error'), 500

def unauthorized(error):
    """Handle 401 Unauthorized errors"""
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'unauthorized'})
        response.status_code = 401
        return response
    return render_template('errors/401.html', title='Unauthorized'), 401

def bad_request(error):
    """Handle 400 Bad Request errors"""
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'bad request'})
        response.status_code = 400
        return response
    return render_template('errors/400.html', title='Bad Request'), 400

def method_not_allowed(error):
    """Handle 405 Method Not Allowed errors"""
    if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
        response = jsonify({'error': 'method not allowed'})
        response.status_code = 405
        return response
    return render_template('errors/405.html', title='Method Not Allowed'), 405
