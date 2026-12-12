# BRIEFREADY
### Turning Unclear Ideas into Structured Requirements

## Overview

BRIEFREADY is an AI-powered web platform designed to transform informal client project requests into structured and understandable software requirements.

It analyses project descriptions, identifies confirmed, unclear and missing requirements, detects vague terminology, generates clarification questions and prepares an organized project brief.

The platform helps clients and development teams establish a shared understanding before software development begins.

## Key Features

- **AI-Powered Requirement Analysis:** Analyses project descriptions and extracts meaningful requirements.
- **Requirement Classification:** Organizes requirements into Confirmed, Unclear and Missing categories.
- **Vague Term Detection:** Identifies expressions that need more specific definitions.
- **Clarification Questions:** Generates relevant questions to resolve uncertainties.
- **Deliverables Checklist:** Organizes expected project deliverables.
- **Developer Suggestions:** Provides optional feature suggestions for consideration.
- **Project Dashboard:** Allows authenticated users to manage their projects.
- **Editable Project Brief:** Creates an organized brief that users can edit and save.
- **PDF Export:** Generates downloadable project documentation.
- **Authentication and Data Protection:** Uses Supabase authentication and Row Level Security to protect project data.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap 5 |
| Backend | Python, Flask |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth |
| AI Integration | Google Gemini API |
| Data Validation | Pydantic |
| PDF Generation | ReportLab |
| API Communication | REST API |

## Project Structure

```text
BRIEFREADY/
│
├── backend/
│   ├── config/
│   ├── middleware/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   ├── app.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── assets/
│   ├── css/
│   ├── js/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── input.html
│   ├── results.html
│   └── brief.html
│
├── database/
│   └── schema.sql
│
├── docs/
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

Install the following before running the project:

- Python 3.10 or later
- pip
- A Supabase project
- A Google Gemini API key
- A modern web browser
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/megaasri-meg/BRIEFREADY.git
cd BRIEFREADY
```

### 2. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment.

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend directory using `.env.example` as a reference.

Configure the following variables:

```env
SECRET_KEY=your_secret_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
GEMINI_API_KEY=your_gemini_api_key
FRONTEND_URL=http://127.0.0.1:5500
PORT=5000
FLASK_DEBUG=False
```

Replace the placeholder values with your own credentials.

Never commit your `.env` file or expose API keys publicly.

### 4. Configure the Database

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute the database schema from `database/schema.sql`.
4. Verify that the required tables, policies and database functions are created.

Ensure Row Level Security is enabled and configured correctly.

### 5. Start the Backend

From the backend directory, activate the virtual environment if necessary and run:

```bash
python app.py
```

The backend will run locally at:

```text
http://127.0.0.1:5000
```

### 6. Start the Frontend

Open the frontend directory using Visual Studio Code.

Use the Live Server extension to launch:

```text
http://127.0.0.1:5500
```

Make sure the frontend API configuration points to the running backend.

## Application Workflow

1. Register or log in to BRIEFREADY.
2. Create a new project.
3. Enter the project name and original client request.
4. Submit the request for AI-powered analysis.
5. Review confirmed, unclear and missing requirements.
6. Examine vague terms, deliverables and clarification questions.
7. Review optional developer suggestions.
8. Generate and edit the structured project brief.
9. Save changes and download the brief as a PDF.

## Security

BRIEFREADY incorporates several security measures:

- Supabase authentication for user identity verification.
- Bearer-token verification for protected API endpoints.
- Row Level Security for project ownership and data access.
- Server-side input validation.
- Environment-based secret configuration.
- Parameterized database operations through the Supabase client.
- Protection against unsafe HTML rendering in frontend content.
- AI prompt instructions that treat submitted project descriptions as untrusted input.

## Current Limitations

- The client questionnaire and response workflow is planned but not fully implemented.
- Developer suggestions are recommendations and require client confirmation.
- Production deployment configuration is separate from the local development setup.

## Future Enhancements

- Interactive client clarification questionnaires.
- Client feedback and approval workflow.
- Collaborative project discussions.
- Advanced project requirement tracking.
- Additional export formats.
- Production deployment and scalability improvements.

## Project Purpose

BRIEFREADY aims to reduce misunderstandings during the early stages of software development by helping teams identify what is known, what is unclear and what needs confirmation before implementation.

**Clarity before development. Better understanding before execution.**