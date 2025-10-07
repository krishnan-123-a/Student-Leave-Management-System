# Student Leave Management System (SLMS)

A comprehensive web-based application for managing student leave requests, built with Flask and modern web technologies.

## Features

### Admin Features
- **Dashboard** - Overview of system statistics and recent activities
- **User Management** - Create, view, edit, and delete user accounts
- **Department Management** - Manage academic departments
- **Course Management** - Create and manage courses within departments
- **Leave Management** - Approve/reject leave applications
- **Reports** - Generate various system reports

### Faculty Features
- **Dashboard** - Overview of pending leave requests
- **Leave Approval** - Approve or reject student leave applications
- **Student Management** - View and manage student records
- **Attendance Tracking** - Mark and manage student attendance

### Student Features
- **Dashboard** - View leave status and balance
- **Leave Application** - Submit new leave requests
- **Leave History** - View past leave applications
- **Profile Management** - Update personal information

## Prerequisites

- Python 3.8+
- PostgreSQL (or SQLite for development)
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd slms
   ```

2. **Create and activate a virtual environment**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory with the following variables:
   ```
   FLASK_APP=run.py
   FLASK_ENV=development
   SECRET_KEY=your-secret-key
   DATABASE_URL=sqlite:///slms.db  # For development
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   MAIL_USE_TLS=1
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-email-password
   ```

5. **Initialize the database**
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

6. **Create an admin user**
   Run the following command and follow the prompts:
   ```bash
   flask create-admin
   ```

## Running the Application

1. **Start the development server**
   ```bash
   flask run
   ```

2. **Access the application**
   Open your browser and go to: http://localhost:5000

## Project Structure

```
slms/
├── app/
│   ├── __init__.py       # Application factory
│   ├── models/           # Database models
│   ├── routes/           # View functions
│   ├── static/           # Static files (CSS, JS, images)
│   └── templates/        # HTML templates
├── migrations/           # Database migration files
├── tests/                # Test files
├── config.py             # Configuration settings
├── requirements.txt      # Project dependencies
└── run.py                # Application entry point
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Screenshots

![Admin Dashboard](/screenshots/admin-dashboard.png)
![Leave Application](/screenshots/leave-application.png)

## Support

For support, please open an issue in the GitHub repository or contact the development team.
