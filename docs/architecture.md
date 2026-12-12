# BRIEFREADY — System Architecture

## 1. Introduction

BRIEFREADY follows a client-server architecture. The frontend provides the user interface, the Flask backend handles application logic and API requests, Supabase manages authentication and persistent data, and Google Gemini performs AI-powered requirement analysis.

## 2. Architecture Overview

The application consists of five major components:

1. Frontend — User interaction and presentation.
2. Backend — Business logic and REST API services.
3. Supabase — Authentication and PostgreSQL database.
4. Google Gemini — AI-powered requirement analysis.
5. ReportLab — Project Brief PDF generation.

## 3. System Architecture Diagram


             USER
              |
              v
       FRONTEND APPLICATION
        HTML / CSS / JavaScript
              |
              | REST API Requests
              v
        FLASK BACKEND
              |
       +------+------+
       |      |      |
       v      v      v
   AUTH API  PROJECT  ANALYSIS
             API      SERVICE
                       |
                +------+------+
                |             |
                v             v
           SUPABASE       GEMINI API
           DATABASE       AI ANALYSIS
                |
                v
         PROJECT DATA
                |
                v
          BRIEF SERVICE
                |
                v
          REPORTLAB PDF
                |
                v
          PROJECT BRIEF


## 4. Frontend Architecture

The frontend is developed using HTML, CSS and JavaScript, with Bootstrap for responsive interface components.

Its responsibilities include:

- User registration and login.
- Project creation and management.
- Submission of project descriptions.
- Display of AI-generated analysis.
- Editing and saving project briefs.
- Downloading project briefs as PDF documents.

The frontend communicates with the backend through REST API endpoints.

## 5. Backend Architecture

The backend uses Python and Flask.

The backend is organized into the following modules:

| Module | Responsibility |
|---|---|
| config | Application configuration and environment variables |
| middleware | Authentication and request verification |
| routes | REST API endpoints |
| schemas | Data models and validation |
| services | Business logic and external service integration |
| utils | Shared utility functions |

The backend validates incoming requests, verifies authentication, processes application operations and communicates with external services.

## 6. Database and Authentication

Supabase provides PostgreSQL database services and user authentication.

The database stores:

- User-owned projects.
- Extracted requirements.
- Deliverables.
- Clarification questions.
- Project questionnaires.
- Client responses.
- Saved project briefs.

Row Level Security (RLS) policies restrict access to project data based on ownership.

Supabase authentication is used to verify user identities and protect authenticated API endpoints.

## 7. AI Integration

Google Gemini is integrated through the Google GenAI Python SDK.

When a user submits a project description:

1. The backend retrieves the project information.
2. The analysis service sends the project details to Gemini.
3. Gemini analyses the request using structured instructions.
4. The generated response is validated using Pydantic models.
5. The backend stores the analysis in Supabase.

The analysis includes:

- Project overview.
- Confirmed requirements.
- Unclear requirements.
- Missing requirements.
- Vague terms.
- Deliverables.
- Clarification questions.
- Optional developer suggestions.

## 8. Project Brief Generation

The Project Brief module combines the original AI analysis with user-edited project information.

Users can:

- Review the generated brief.
- Edit the project overview and supported brief sections.
- Save changes as versioned records.
- Copy the brief.
- Print the brief.
- Download the brief as a PDF.

ReportLab is used by the backend to generate PDF documents.

## 9. Data Flow

The main application workflow is:

1. User registers or logs in.
2. User creates a project.
3. Frontend sends project information to Flask.
4. Flask validates the request and stores the project in Supabase.
5. The analysis service sends the project description to Gemini.
6. Gemini generates structured requirement analysis.
7. Pydantic validates the generated response.
8. Analysis results are stored in Supabase.
9. Frontend displays the results.
10. User reviews and edits the Project Brief.
11. Backend saves the updated brief.
12. User downloads the generated PDF.

## 10. Security Architecture

BRIEFREADY incorporates:

- Supabase authentication.
- Bearer-token verification.
- Protected backend API endpoints.
- Database Row Level Security.
- Server-side input validation.
- Environment-based secret management.
- Safe frontend text rendering.
- AI prompt-injection protection instructions.

## 11. Conclusion

The BRIEFREADY architecture separates presentation, application logic, database management and AI processing.

This modular structure makes the application easier to maintain and provides a foundation for future enhancements such as client questionnaires, collaborative clarification and approval workflows.