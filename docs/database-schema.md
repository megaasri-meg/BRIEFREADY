# BRIEFREADY – Database Schema Documentation

## 1. Overview

BRIEFREADY uses Supabase PostgreSQL as its primary database.

The database stores project requests, extracted requirements, deliverables, clarification questions, client questionnaires, client responses and generated project briefs.

The database is designed with relational integrity, ownership-based access control and Row Level Security (RLS).

## 2. Database Tables

The database contains eight main tables.

| No. | Table | Purpose |
|---|---|---|
| 1 | projects | Stores project information and original client requests. |
| 2 | requirements | Stores extracted and classified project requirements. |
| 3 | deliverables | Stores project deliverables and their completion status. |
| 4 | clarification_questions | Stores questions generated for unclear or missing requirements. |
| 5 | questionnaires | Stores shareable client questionnaires. |
| 6 | questionnaire_questions | Connects clarification questions with questionnaires. |
| 7 | client_responses | Stores answers submitted by clients. |
| 8 | project_briefs | Stores generated project briefs and their versions. |

## 3. Table Relationships

- One project can contain multiple requirements.
- One project can contain multiple deliverables.
- One project can contain multiple clarification questions.
- One project can have multiple questionnaires.
- One questionnaire can contain multiple clarification questions.
- One questionnaire question can have multiple stored responses.
- One project can have multiple versions of its generated brief.

The database uses UUID primary keys and foreign keys to maintain relationships.

Composite foreign keys ensure that requirements, questionnaires and clarification questions cannot be incorrectly linked across different projects.

## 4. Requirement Classification

Each extracted requirement has a classification status.

| Status | Meaning |
|---|---|
| CONFIRMED | Explicitly stated in the original client request. |
| UNCLEAR | Mentioned but insufficiently explained. |
| MISSING | A relevant project-critical detail that has not been provided. |

Confirmed requirements must include supporting evidence from the original request.

Each requirement can also have a priority:

- HIGH
- MEDIUM
- LOW

## 5. Project Analysis Status

The projects table maintains the analysis status.

| Status | Meaning |
|---|---|
| PENDING | Project request is waiting for analysis. |
| COMPLETED | Analysis has finished successfully. |
| FAILED | Analysis encountered an error. |

## 6. Deliverable Tracking

Each deliverable contains:

**Confirmation status**
- CONFIRMED
- TO_BE_CONFIRMED

**Completion status**
- NOT_STARTED
- IN_PROGRESS
- COMPLETED

This allows the system to distinguish between a deliverable that has been agreed upon and one that has actually been completed.

## 7. Project Brief Versioning

The project_briefs table stores generated project briefs in JSONB format.

Each brief contains:
- Project ID
- Version number
- Brief content
- Creation timestamp
- Last updated timestamp

A unique constraint on project ID and version number prevents duplicate versions for the same project.

## 8. Database Security

BRIEFREADY uses Supabase Row Level Security (RLS).

RLS is enabled on all eight application tables.

Authenticated users can access only the records associated with projects they own.

The projects table checks ownership using:

`auth.uid() = owner_id`

Child tables verify project ownership through their relationship with the projects table.

The database permissions follow the principle of least privilege:

| Role | Permissions |
|---|---|
| anon | No direct table privileges |
| authenticated | SELECT, INSERT, UPDATE, DELETE |

TRUNCATE, REFERENCES and TRIGGER privileges are revoked from the authenticated role.

Public client questionnaire submissions are intended to be handled through a controlled Flask backend endpoint rather than unrestricted anonymous database access.

The backend must validate questionnaire tokens, expiration, active status and project ownership where applicable.

## 9. Database Indexes

Indexes are created to improve query performance.

Important indexed columns include:
- projects.owner_id
- requirements.project_id
- requirements.status
- deliverables.project_id
- clarification_questions.project_id
- questionnaires.project_id
- questionnaire_questions relationship columns
- client_responses.questionnaire_question_id
- project_briefs.project_id

## 10. Timestamp Management

The database uses a PostgreSQL trigger function named:

`public.update_updated_at()`

It automatically updates the updated_at timestamp when records are modified in:

- projects
- requirements
- project_briefs

## 11. Database Security Testing

Two Supabase test accounts were created to verify ownership-based access restrictions.

The following tests were performed using simulated authenticated-user contexts in the Supabase SQL Editor:

| Test | Result |
|---|---|
| User A creates their own project | PASS |
| User B attempts to view User A's project | PASS |
| User A attempts to create a project owned by User B | PASS |
| User B attempts to insert a requirement into User A's project | PASS |
| User B attempts to view User A's requirements | PASS |
| User B attempts to insert a deliverable into User A's project | PASS |
| User B attempts to insert clarification questions into User A's project | PASS |
| User B attempts to create a questionnaire for User A's project | PASS |
| User B attempts to create a project brief for User A's project | PASS |
| User B attempts to insert questionnaire-question relationships | PASS |
| User B attempts to insert client responses | PASS |

These tests verify the policies under simulated authenticated-user contexts. Testing with real Supabase authentication tokens and reviewing backend authorization are still required.

## 12. Main Database File

The complete database definition is maintained in:

`database/schema.sql`

It contains:
- Table definitions
- Primary and foreign keys
- Constraints
- Indexes
- RLS policies
- Table permissions
- Timestamp functions and triggers

This file serves as the database setup reference for the development team.

---

**Project:** BRIEFREADY  
**Database:** Supabase PostgreSQL  
**Version:** Initial database schema