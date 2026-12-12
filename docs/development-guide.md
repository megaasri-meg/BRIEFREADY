# BRIEFREADY — Development Guide

## 1. Introduction

This guide explains how to configure, run and maintain the BRIEFREADY application in a local development environment.

## 2. Development Requirements

Install the following:

- Python 3.10 or later
- pip package manager
- Visual Studio Code
- Modern web browser
- Supabase account
- Google Gemini API key

## 3. Repository Structure

The project contains three main areas:

- backend: Flask application and API services.
- frontend: HTML, CSS and JavaScript interface.
- database: PostgreSQL schema and database configuration.

The docs directory contains project documentation.

## 4. Backend Setup

Navigate to the backend directory.

Create a virtual environment:

python -m venv .venv

Activate it using Windows PowerShell:

.venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

## 5. Environment Configuration

Create a .env file inside the backend directory.

Configure the required environment variables using .env.example as a reference.

Required variables:

- SECRET_KEY
- SUPABASE_URL
- SUPABASE_ANON_KEY
- GEMINI_API_KEY
- FRONTEND_URL
- PORT
- FLASK_DEBUG

Never commit actual credentials to the repository.

## 6. Database Setup

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute database/schema.sql.
4. Verify the required tables and database functions.
5. Confirm that Row Level Security policies are enabled.

## 7. Running the Backend

Activate the virtual environment and execute:

python app.py

The local backend address is:

http://127.0.0.1:5000

The health endpoint can be used to verify backend availability:

http://127.0.0.1:5000/api/health

## 8. Running the Frontend

Open the frontend directory in Visual Studio Code.

Launch the application using the Live Server extension.

The expected local frontend address is:

http://127.0.0.1:5500

Ensure the API base URL in frontend/js/config.js points to the running backend.

## 9. Development Guidelines

- Keep frontend and backend responsibilities separate.
- Validate input on the backend.
- Use environment variables for sensitive configuration.
- Preserve existing API response structures when modifying services.
- Follow existing naming conventions.
- Test affected functionality after every significant change.
- Review database ownership policies before modifying database operations.

## 10. Troubleshooting

### Backend does not start

Check:
- Virtual environment activation.
- Installed dependencies.
- Environment variable configuration.
- Flask application logs.

### Database connection fails

Check:
- Supabase project URL.
- Supabase API key.
- Internet connectivity.
- Database availability.

### AI analysis fails

Check:
- Gemini API key.
- API usage limits.
- Network connectivity.
- Backend error logs.

### Frontend cannot communicate with backend

Check:
- Flask server availability.
- API_BASE_URL configuration.
- CORS configuration.
- Browser developer console.

## 11. Conclusion

Following this guide helps developers configure and run BRIEFREADY consistently while maintaining its modular structure and security practices.