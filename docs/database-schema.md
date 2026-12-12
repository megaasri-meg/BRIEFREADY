# BRIEFREADY — Database Documentation

## 1. Introduction

BRIEFREADY uses Supabase PostgreSQL as its database management system.

The database stores user projects, AI-generated requirements, deliverables, clarification questions and saved project briefs.

Supabase Row Level Security (RLS) protects project information and restricts access based on ownership.

## 2. Database Tables

The application contains eight main tables.

Table - Purpose

projects - Stores project details and original client requests
requirements -  Stores extracted project requirements
 deliverables - Stores expected project deliverables
clarification_questions - Stores questions generated to resolve unclear requirements
questionnaires - Stores questionnaire information
questionnaire_questions - Stores individual questionnaire questions
client_responses - Stores responses submitted by clients
project_briefs - Stores editable and versioned project briefs

## 3. Table Relationships

- A project can contain multiple requirements.
- A project can contain multiple deliverables.
- A project can contain multiple clarification questions.
- A project can contain multiple questionnaires.
- A questionnaire can contain multiple questions.
- A questionnaire question can have client responses.
- A project can have multiple saved brief versions.

Project-related records are associated with their parent project through project identifiers.

## 4. Authentication and Ownership

Supabase Auth manages user authentication.

Each project is associated with an owner through its owner identifier.

Row Level Security ensures that authenticated users can access only records associated with their own projects.

## 5. Row Level Security Policies

RLS is enabled on all eight tables.

The policies enforce the following rules:

- Users can access only their own projects.
- Users cannot access another user's requirements.
- Users cannot access another user's deliverables.
- Users cannot access another user's clarification questions.
- Users cannot access another user's questionnaires.
- Users cannot access another user's questionnaire questions.
- Users cannot access another user's client responses.
- Users cannot access another user's saved project briefs.

Ownership checks are applied to both existing records and new or updated records.

## 6. Database Function

BRIEFREADY uses a PostgreSQL function named replace_project_analysis.

Its responsibilities include:

- Replacing previously generated requirements.
- Updating the project overview.
- Replacing vague-term information.
- Updating deliverables.
- Updating clarification questions.
- Updating optional developer suggestions.
- Updating the project analysis status.

The function uses the authenticated user's database permissions and ownership checks.

## 7. Project Brief Versioning

The project_briefs table stores saved project brief versions.

Each version contains:

- Project identifier.
- Version number.
- Brief content.
- Creation information.

A unique constraint on project identifier and version number prevents duplicate version numbers for the same project.

## 8. Security Measures

- Supabase authentication.
- Row Level Security on all eight tables.
- Project ownership verification.
- Restricted database privileges.
- Authenticated access to protected operations.
- Database-level constraints for data integrity.

## 9. Future Enhancements

The questionnaire and client-response tables provide a foundation for future functionality, including interactive client questionnaires and clarification approval workflows.

These workflows are planned enhancements and are not yet fully implemented.