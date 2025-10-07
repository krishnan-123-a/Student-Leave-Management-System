from datetime import datetime
from app import db

class Department(db.Model):
    """Model for academic departments"""
    __tablename__ = 'department'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    courses = db.relationship('Course', backref='department', lazy='dynamic')
    faculty = db.relationship('Faculty', backref='department', lazy='dynamic')
    
    def __repr__(self):
        return f'<Department {self.code} - {self.name}>'

class Course(db.Model):
    """Model for academic courses"""
    __tablename__ = 'course'
    
    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    credits = db.Column(db.Integer, default=3)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    students = db.relationship('Student', backref='course', lazy='dynamic')
    
    def __repr__(self):
        return f'<Course {self.code} - {self.name}>'

class Student(db.Model):
    """Model for student information (extends User)"""
    __tablename__ = 'student'
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    admission_date = db.Column(db.Date, nullable=False)
    graduation_date = db.Column(db.Date)
    current_semester = db.Column(db.Integer, default=1)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('student_profile', uselist=False))
    
    def __repr__(self):
        return f'<Student {self.student_id} - {self.user.get_full_name()}>'

class Faculty(db.Model):
    """Model for faculty information (extends User)"""
    __tablename__ = 'faculty'
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)
    designation = db.Column(db.String(100))
    joining_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('faculty_profile', uselist=False))
    
    def __repr__(self):
        return f'<Faculty {self.employee_id} - {self.user.get_full_name()}>'
