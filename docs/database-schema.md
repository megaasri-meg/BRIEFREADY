# BRIEFREADY – Database Schema Documentation

## 1. Database Overview

BRIEFREADY uses PostgreSQL through Supabase.

The database stores project information, extracted requirements, deliverables, clarification questions, client responses and generated project briefs.

Supabase Authentication manages user identities, while PostgreSQL Row Level Security (RLS) protects project data.

## 2. Database Tables

### 2.1 projects

Stores projects submitted by authenticated users.

- project_id: Unique project identifier.
- owner_id: References the authenticated Supabase user.
- project_name: Name of the project.
- original_request: Original client request.
- project_overview: Generated project overview.
- analysis_status: PENDING, COMPLETED or FAILED.
- created_at: Project creation timestamp.
- updated_at: Last modification timestamp.

### 2.2 requirements

Stores requirements extracted from the original client request.

- requirement_id: Unique requirement identifier.
- project_id: Associated project.
- requirement_name: Requirement title.
- category: Requirement category.
- description: Requirement explanation.
- status: CONFIRMED, UNCLEAR or MISSING.
- priority: HIGH, MEDIUM or LOW.
- evidence: Supporting text from the original request.
- classification_reason: Explanation of the classification.
- created_at: Creation timestamp.
- updated_at: Last modification timestamp.

Important: A requirement must have supporting evidence before it can be classified as CONFIRMED.

### 2.3 deliverables

Stores project deliverables and checklist items.

- deliverable_id: Unique identifier.
- project_id: Associated project.
- requirement_id: Related requirement.
- title: Deliverable title.
- description: Deliverable description.
- confirmation_status: CONFIRMED or TO_BE_CONFIRMED.
- completion_status: NOT_STARTED, IN_PROGRESS or COMPLETED.
- created_at: Creation timestamp.

### 2.4 clarification_questions

Stores AI-generated questions for unresolved requirements.

- question_id: Unique identifier.
- project_id: Associated project.
- requirement_id: Related requirement.
- question_text: Question for the client.
- purpose: Reason for asking the question.
- priority: HIGH, MEDIUM or LOW.
- created_at: Creation timestamp.

### 2.5 questionnaires

Stores questionnaires shared with clients.

- questionnaire_id: Unique identifier.
- project_id: Associated project.
- title: Questionnaire title.
- share_token_hash: Secure hash of the sharing token.
- is_active: Questionnaire availability.
- expires_at: Expiration timestamp.
- created_at: Creation timestamp.

### 2.6 questionnaire_questions

Connects clarification questions to questionnaires.

- questionnaire_question_id: Unique identifier.
- questionnaire_id: Associated questionnaire.
- question_id: Associated clarification question.
- created_at: Creation timestamp.

### 2.7 client_responses

Stores answers submitted by clients.

- response_id: Unique identifier.
- questionnaire_question_id: Associated questionnaire question.
- answer: Client's response.
- submitted_at: Submission timestamp.

### 2.8 project_briefs

Stores generated project briefs and their revision history.

- brief_id: Unique identifier.
- project_id: Associated project.
- version_number: Brief version.
- brief_content: Structured JSONB document.
- created_at: Creation timestamp.
- updated_at: Last modification timestamp.

## 3. Database Relationships

- One user can own multiple projects.
- One project can contain multiple requirements.
- One project can contain multiple deliverables.
- One project can contain multiple clarification questions.
- One project can have multiple questionnaires.
- One questionnaire can contain multiple questions.
- Client responses are associated with questionnaire questions.
- One project can have multiple versions of its project brief.

## 4. Authentication and Security

Supabase Authentication manages registration and login.

The projects table references auth.users through owner_id.

Row Level Security is enabled on all eight application tables.

Authenticated users can access records belonging to their own projects through the configured RLS policies.

The Flask backend must independently verify authentication and project ownership.

The Supabase service-role key must only be used on the backend and must never be exposed in frontend code or committed to GitHub.

Client questionnaire submissions must be processed through a controlled backend endpoint.

## 5. Database Automation

The database includes an update_updated_at() PostgreSQL function.

Triggers automatically update the updated_at field when records in the following tables are modified:

- projects
- requirements
- project_briefs

## 6. Backend Integration Requirements

The backend developer should:

1. Integrate Supabase Authentication.
2. Verify authenticated users on protected API endpoints.
3. Verify project ownership before accessing project data.
4. Store extracted requirements with their evidence and classification.
5. Generate deliverables and clarification questions.
6. Manage questionnaire creation and client responses.
7. Generate and maintain project brief versions.
8. Never mark ambiguous client answers as confirmed automatically.

## 7. Technology

- Database: PostgreSQL
- Database Platform: Supabase
- Authentication: Supabase Auth
- Database Security: Row Level Security
- Structured Brief Storage: JSONB
- Backend Framework: Python Flask
- AI Integration: Gemini API