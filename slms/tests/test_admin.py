import pytest
from flask import url_for
from app import create_app, db
from app.models import User, Department, Course, Leave
from app.forms.admin import CreateDepartmentForm, CreateCourseForm

class TestAdminRoutes:
    def setup_method(self):
        """Set up test environment"""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        
        # Create test database
        db.create_all()
        
        # Create test admin user
        admin = User(
            username='admin',
            email='admin@example.com',
            password='password',
            is_admin=True
        )
        db.session.add(admin)
        
        # Create test department
        dept = Department(
            name='Computer Science',
            code='CS',
            description='Computer Science Department'
        )
        db.session.add(dept)
        db.session.commit()
        
        # Create test course
        course = Course(
            code='CS101',
            name='Introduction to Computer Science',
            credits=3,
            department_id=dept.id
        )
        db.session.add(course)
        db.session.commit()
        
        # Login as admin
        self.client.post(url_for('auth.login'), data={
            'email': 'admin@example.com',
            'password': 'password'
        }, follow_redirects=True)
    
    def teardown_method(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_admin_dashboard(self):
        ""Test admin dashboard access"""
        response = self.client.get(url_for('admin.dashboard'))
        assert response.status_code == 200
        assert b'Admin Dashboard' in response.data
    
    def test_manage_departments(self):
        ""Test department management page"""
        response = self.client.get(url_for('admin.manage_departments'))
        assert response.status_code == 200
        assert b'Manage Departments' in response.data
    
    def test_create_department(self):
        ""Test department creation"""
        response = self.client.post(url_for('admin.create_department'), data={
            'name': 'Mathematics',
            'code': 'MATH',
            'description': 'Mathematics Department',
            'is_active': True,
            'submit': True
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Department created successfully' in response.data
        
        # Verify department was created
        dept = Department.query.filter_by(code='MATH').first()
        assert dept is not None
        assert dept.name == 'Mathematics'
    
    def test_edit_department(self):
        ""Test department editing"""
        dept = Department.query.filter_by(code='CS').first()
        
        response = self.client.post(
            url_for('admin.edit_department', department_id=dept.id),
            data={
                'name': 'Computer Science & Engineering',
                'code': 'CSE',
                'description': 'Updated department description',
                'is_active': True,
                'submit': True
            },
            follow_redirects=True
        )
        
        assert response.status_code == 200
        assert b'Department updated successfully' in response.data
        
        # Verify changes
        updated_dept = Department.query.get(dept.id)
        assert updated_dept.name == 'Computer Science & Engineering'
        assert updated_dept.code == 'CSE'
    
    def test_delete_department(self):
        ""Test department deletion"""
        dept = Department.query.filter_by(code='CS').first()
        
        response = self.client.post(
            url_for('admin.delete_department', department_id=dept.id),
            follow_redirects=True
        )
        
        assert response.status_code == 200
        assert b'Department deleted successfully' in response.data
        
        # Verify department was deleted
        assert Department.query.get(dept.id) is None
    
    def test_manage_courses(self):
        ""Test course management page"""
        response = self.client.get(url_for('admin.manage_courses'))
        assert response.status_code == 200
        assert b'Manage Courses' in response.data
    
    def test_create_course(self):
        ""Test course creation"""
        dept = Department.query.filter_by(code='CS').first()
        
        response = self.client.post(url_for('admin.create_course'), data={
            'code': 'CS102',
            'name': 'Data Structures',
            'description': 'Introduction to data structures',
            'credits': 4,
            'department_id': dept.id,
            'is_active': True,
            'submit': True
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Course created successfully' in response.data
        
        # Verify course was created
        course = Course.query.filter_by(code='CS102').first()
        assert course is not None
        assert course.name == 'Data Structures'
    
    def test_manage_leaves(self):
        ""Test leave management page"""
        response = self.client.get(url_for('admin.manage_leaves'))
        assert response.status_code == 200
        assert b'Manage Leave Applications' in response.data
    
    def test_manage_users(self):
        ""Test user management page"""
        response = self.client.get(url_for('admin.manage_users'))
        assert response.status_code == 200
        assert b'Manage Users' in response.data

if __name__ == '__main__':
    pytest.main()
