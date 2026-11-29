# QuizSite

A Django-based online quiz and examination platform for students, teachers, and administrators.

## About Me

Hi! I'm Mohammad Khawaja, a Python and Django developer and a technical-vocational student interested in software development and web technologies.

I created QuizSite as a project to improve my Django skills and build a practical online examination platform.

## About the Project

QuizSite is a web-based quiz and examination system built with Django.

The platform allows teachers to create quizzes, manage questions, organize students into classes, and review quiz results.

The project includes a role-based system for managing users, classes, quizzes, and examination results.

## Features

- User registration and login
- Role-based access control
- Student and teacher account management
- Class creation and management
- Student membership requests
- Teacher assignment requests
- Quiz creation and management
- Multiple-choice questions
- Correct answer management
- Quiz results management
- Administrator dashboard
- Login protection using Django Axes
- Responsive and dark-themed user interface

## User Roles

### Normal User

- Create an account
- Request to join a class
- Request to become a student or teacher

### Student

- View assigned classes
- Access available quizzes
- Take quizzes
- View quiz results

### Teacher

- Manage assigned classes
- Create and manage quizzes
- Manage quiz questions
- View students in assigned classes
- Review student results

### Administrator

- Manage users
- Manage classes
- Approve or reject membership requests
- Assign teachers to classes
- Manage the platform

## Technologies

- Python
- Django
- SQLite
- HTML
- CSS
- Django Axes

## Installation

### 1. Clone the Repository

git clone https://github.com/Mohammad-Khawaja/QuizSite.git

### 2. Navigate to the Project Directory

cd QuizSite

### 3. Create a Virtual Environment

python -m venv venv

### 4. Activate the Virtual Environment

On Linux, Termux, or macOS:

source venv/bin/activate

On Windows:

venv\Scripts\activate

### 5. Install Dependencies

pip install -r requirements.txt

### 6. Configure Environment Variables

Create a file named `config.env` inside the `keys` directory.

Add your Django secret key:

SECRET_KEY=your-secret-key

Replace `your-secret-key` with a secure secret key.

### 7. Apply Database Migrations

python manage.py migrate

### 8. Create the Initial Administrator

python manage.py create_admin

This command creates the initial administrator account.

An administrator account with the `admin` role is required to manage the platform.

### 9. Run the Development Server

python manage.py runserver

Open the following address in your browser:

http://127.0.0.1:8000/

## Project Structure

- `accounts/` — User accounts, authentication, and roles
- `classes/` — Classes, memberships, and teacher assignments
- `quizzes/` — Quizzes, questions, and choices
- `results/` — Quiz attempts and results
- `config/` — Django project settings and configuration
- `templates/` — HTML templates
- `static/` — CSS and other static files
- `keys/` — Environment configuration files

## License

This project is publicly available on GitHub.

Unless a license is added to this repository, the project remains under its default copyright protection. Public visibility does not automatically grant permission to reuse, distribute, or modify the code.
