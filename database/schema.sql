-- =====================================================
-- BRIEFREADY DATABASE SCHEMA
-- Database: Supabase PostgreSQL
-- =====================================================

-- 1. EXTENSIONS
CREATE EXTENSION IF NOT EXISTS pgcrypto;


-- =====================================================
-- 2. PROJECTS
-- =====================================================

CREATE TABLE public.projects (
    project_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    original_request TEXT NOT NULL,
    project_overview TEXT,
    developer_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,

    analysis_status VARCHAR(30) NOT NULL DEFAULT 'PENDING'
        CHECK (analysis_status IN ('PENDING', 'COMPLETED', 'FAILED')),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- =====================================================
-- 3. REQUIREMENTS
-- =====================================================

CREATE TABLE public.requirements (
    requirement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL
        REFERENCES public.projects(project_id) ON DELETE CASCADE,

    requirement_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    description TEXT,

    status VARCHAR(30) NOT NULL
        CHECK (status IN ('CONFIRMED', 'UNCLEAR', 'MISSING')),

    priority VARCHAR(20)
        CHECK (priority IN ('HIGH', 'MEDIUM', 'LOW')),

    evidence TEXT,
    classification_reason TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT confirmed_requirement_has_evidence
        CHECK (status <> 'CONFIRMED' OR evidence IS NOT NULL),

    CONSTRAINT uq_requirements_project_requirement
        UNIQUE (project_id, requirement_id)
);


-- =====================================================
-- 4. DELIVERABLES
-- =====================================================

CREATE TABLE public.deliverables (
    deliverable_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL
        REFERENCES public.projects(project_id) ON DELETE CASCADE,

    requirement_id UUID,

    title VARCHAR(255) NOT NULL,
    description TEXT,

    confirmation_status VARCHAR(30) NOT NULL DEFAULT 'TO_BE_CONFIRMED'
        CHECK (confirmation_status IN ('CONFIRMED', 'TO_BE_CONFIRMED')),

    completion_status VARCHAR(30) NOT NULL DEFAULT 'NOT_STARTED'
        CHECK (completion_status IN ('NOT_STARTED', 'IN_PROGRESS', 'COMPLETED')),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_deliverable_requirement_same_project
        FOREIGN KEY (project_id, requirement_id)
        REFERENCES public.requirements(project_id, requirement_id)
        ON DELETE SET NULL (requirement_id)
);


-- =====================================================
-- 5. CLARIFICATION QUESTIONS
-- =====================================================

CREATE TABLE public.clarification_questions (
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL
        REFERENCES public.projects(project_id) ON DELETE CASCADE,

    requirement_id UUID,

    question_text TEXT NOT NULL,
    purpose TEXT,

    priority VARCHAR(20)
        CHECK (priority IN ('HIGH', 'MEDIUM', 'LOW')),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_questions_project_question
        UNIQUE (project_id, question_id),

    CONSTRAINT fk_question_requirement_same_project
        FOREIGN KEY (project_id, requirement_id)
        REFERENCES public.requirements(project_id, requirement_id)
        ON DELETE SET NULL (requirement_id)
);


-- =====================================================
-- 6. QUESTIONNAIRES
-- =====================================================

CREATE TABLE public.questionnaires (
    questionnaire_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL
        REFERENCES public.projects(project_id) ON DELETE CASCADE,

    title VARCHAR(255) NOT NULL,
    share_token_hash VARCHAR(255) NOT NULL UNIQUE,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    expires_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_questionnaires_project_questionnaire
        UNIQUE (project_id, questionnaire_id)
);


-- =====================================================
-- 7. QUESTIONNAIRE QUESTIONS
-- =====================================================

CREATE TABLE public.questionnaire_questions (
    questionnaire_question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL,

    questionnaire_id UUID NOT NULL,
    question_id UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_questionnaire_question
        UNIQUE (questionnaire_id, question_id),

    CONSTRAINT fk_questionnaire_same_project
        FOREIGN KEY (project_id, questionnaire_id)
        REFERENCES public.questionnaires(project_id, questionnaire_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_question_same_project
        FOREIGN KEY (project_id, question_id)
        REFERENCES public.clarification_questions(project_id, question_id)
        ON DELETE CASCADE
);


-- =====================================================
-- 8. CLIENT RESPONSES
-- =====================================================

CREATE TABLE public.client_responses (
    response_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    questionnaire_question_id UUID NOT NULL
        REFERENCES public.questionnaire_questions(questionnaire_question_id)
        ON DELETE CASCADE,

    answer TEXT NOT NULL,

    submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- =====================================================
-- 9. PROJECT BRIEFS
-- =====================================================

CREATE TABLE public.project_briefs (
    brief_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL
        REFERENCES public.projects(project_id) ON DELETE CASCADE,

    version_number INTEGER NOT NULL DEFAULT 1
        CHECK (version_number > 0),

    brief_content JSONB NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_project_brief_version
        UNIQUE (project_id, version_number)
);


-- =====================================================
-- 10. INDEXES
-- =====================================================

CREATE INDEX idx_projects_owner
ON public.projects(owner_id);

CREATE INDEX idx_requirements_project
ON public.requirements(project_id);

CREATE INDEX idx_requirements_status
ON public.requirements(status);

CREATE INDEX idx_deliverables_project
ON public.deliverables(project_id);

CREATE INDEX idx_clarification_questions_project
ON public.clarification_questions(project_id);

CREATE INDEX idx_questionnaires_project
ON public.questionnaires(project_id);

CREATE INDEX idx_questionnaire_questions_project_questionnaire
ON public.questionnaire_questions(project_id, questionnaire_id);

CREATE INDEX idx_questionnaire_questions_project_question
ON public.questionnaire_questions(project_id, question_id);

CREATE INDEX idx_client_responses_questionnaire_question
ON public.client_responses(questionnaire_question_id);

CREATE INDEX idx_project_briefs_project
ON public.project_briefs(project_id);


-- =====================================================
-- 11. ROW LEVEL SECURITY
-- =====================================================

ALTER TABLE public.projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.requirements ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.deliverables ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.clarification_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questionnaires ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questionnaire_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.client_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_briefs ENABLE ROW LEVEL SECURITY;


-- =====================================================
-- 12. RLS POLICIES
-- Only project owners can access their project data.
-- =====================================================

-- PROJECTS

CREATE POLICY projects_owner_policy
ON public.projects
FOR ALL
TO authenticated
USING (auth.uid() = owner_id)
WITH CHECK (auth.uid() = owner_id);


-- REQUIREMENTS

CREATE POLICY requirements_owner_policy
ON public.requirements
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = requirements.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = requirements.project_id
        AND p.owner_id = auth.uid()
    )
);


-- DELIVERABLES

CREATE POLICY deliverables_owner_policy
ON public.deliverables
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = deliverables.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = deliverables.project_id
        AND p.owner_id = auth.uid()
    )
);


-- CLARIFICATION QUESTIONS

CREATE POLICY clarification_questions_owner_policy
ON public.clarification_questions
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = clarification_questions.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = clarification_questions.project_id
        AND p.owner_id = auth.uid()
    )
);


-- QUESTIONNAIRES

CREATE POLICY questionnaires_owner_policy
ON public.questionnaires
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaires.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaires.project_id
        AND p.owner_id = auth.uid()
    )
);


-- QUESTIONNAIRE QUESTIONS

CREATE POLICY questionnaire_questions_owner_policy
ON public.questionnaire_questions
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaire_questions.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaire_questions.project_id
        AND p.owner_id = auth.uid()
    )
);


-- CLIENT RESPONSES

CREATE POLICY client_responses_owner_policy
ON public.client_responses
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_questions qq
        JOIN public.projects p
            ON p.project_id = qq.project_id
        WHERE qq.questionnaire_question_id =
            client_responses.questionnaire_question_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_questions qq
        JOIN public.projects p
            ON p.project_id = qq.project_id
        WHERE qq.questionnaire_question_id =
            client_responses.questionnaire_question_id
        AND p.owner_id = auth.uid()
    )
);


-- PROJECT BRIEFS

CREATE POLICY project_briefs_owner_policy
ON public.project_briefs
FOR ALL
TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = project_briefs.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = project_briefs.project_id
        AND p.owner_id = auth.uid()
    )
);


-- =====================================================
-- 13. TABLE PERMISSIONS
-- =====================================================

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA public
FROM anon;

REVOKE TRUNCATE, REFERENCES, TRIGGER
ON ALL TABLES IN SCHEMA public
FROM authenticated;

GRANT SELECT, INSERT, UPDATE, DELETE
ON ALL TABLES IN SCHEMA public
TO authenticated;


-- =====================================================
-- 14. UPDATED_AT FUNCTION
-- =====================================================

CREATE OR REPLACE FUNCTION public.update_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;


-- =====================================================
-- 15. TIMESTAMP TRIGGERS
-- =====================================================

CREATE TRIGGER update_projects_timestamp
BEFORE UPDATE ON public.projects
FOR EACH ROW
EXECUTE FUNCTION public.update_updated_at();


CREATE TRIGGER update_requirements_timestamp
BEFORE UPDATE ON public.requirements
FOR EACH ROW
EXECUTE FUNCTION public.update_updated_at();


CREATE TRIGGER update_project_briefs_timestamp
BEFORE UPDATE ON public.project_briefs
FOR EACH ROW
EXECUTE FUNCTION public.update_updated_at();


-- =====================================================
-- END OF BRIEFREADY DATABASE SCHEMA
-- =====================================================