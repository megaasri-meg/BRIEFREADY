# BRIEFREADY — API Documentation

## 1. Introduction

BRIEFREADY uses REST APIs to connect its frontend with its Python Flask backend.

**Base URL (local development):**

http://127.0.0.1:5000/api

Protected endpoints require a valid Supabase access token.

**Authentication Header:**

Authorization: Bearer <access_token>

## 2. Authentication APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Register a new user |
| POST | /auth/login | Authenticate an existing user |

## 3. Project APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /projects | Create a project |
| GET | /projects | Retrieve the authenticated user's projects |
| GET | /projects/<project_id> | Retrieve a specific project |
| PUT | /projects/<project_id> | Update project information |

## 4. Requirement Analysis APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /projects/<project_id>/analyze | Analyse a project using Gemini |
| GET | /projects/<project_id>/analysis | Retrieve saved analysis results |

Analysis includes:
- Project overview
- Confirmed requirements
- Unclear requirements
- Missing requirements
- Vague terms
- Deliverables
- Clarification questions
- Optional developer suggestions

## 5. Project Brief APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /projects/<project_id>/brief | Retrieve the latest saved brief |
| PUT | /projects/<project_id>/brief | Save an edited project brief |
| GET | /projects/<project_id>/brief/pdf | Generate and download a PDF brief |

Saved briefs support version tracking.

## 6. Health Check

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Check backend availability |

## 7. Common HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created |
| 400 | Invalid request data |
| 401 | Authentication required or invalid |
| 404 | Resource not found |
| 500 | Internal server error |

## 8. Security

- Protected endpoints require a valid Supabase access token.
- Requests are validated by the backend.
- Project ownership is enforced through Supabase Row Level Security.
- Sensitive credentials are stored in environment variables.

## 9. Future API Enhancements

Client questionnaire creation, question management and client response submission are planned enhancements. Their API workflow is not yet implemented.