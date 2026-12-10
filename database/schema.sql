-- ==========================================
-- BRIEFREADY DATABASE SCHEMA
-- PostgreSQL + Supabase
-- ==========================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. PROJECTS
CREATE TABLE public.projects (
    project_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    original_request TEXT NOT NULL,
    project_overview TEXT,
    analysis_status VARCHAR(30) NOT NULL DEFAULT 'PENDING'
        CHECK (analysis_status IN ('PENDING', 'COMPLETED', 'FAILED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. REQUIREMENTS
CREATE TABLE public.requirements (
    requirement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.projects(project_id) ON DELETE CASCADE,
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
        CHECK (status <> 'CONFIRMED' OR evidence IS NOT NULL)
);

-- 3. DELIVERABLES
CREATE TABLE public.deliverables (
    deliverable_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.projects(project_id) ON DELETE CASCADE,
    requirement_id UUID REFERENCES public.requirements(requirement_id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    confirmation_status VARCHAR(30) NOT NULL DEFAULT 'TO_BE_CONFIRMED'
        CHECK (confirmation_status IN ('CONFIRMED', 'TO_BE_CONFIRMED')),
    completion_status VARCHAR(30) NOT NULL DEFAULT 'NOT_STARTED'
        CHECK (completion_status IN ('NOT_STARTED', 'IN_PROGRESS', 'COMPLETED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. CLARIFICATION QUESTIONS
CREATE TABLE public.clarification_questions (
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.projects(project_id) ON DELETE CASCADE,
    requirement_id UUID REFERENCES public.requirements(requirement_id) ON DELETE SET NULL,
    question_text TEXT NOT NULL,
    purpose TEXT,
    priority VARCHAR(20)
        CHECK (priority IN ('HIGH', 'MEDIUM', 'LOW')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. QUESTIONNAIRES
CREATE TABLE public.questionnaires (
    questionnaire_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.projects(project_id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    share_token_hash VARCHAR(255) NOT NULL UNIQUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. QUESTIONNAIRE QUESTIONS
CREATE TABLE public.questionnaire_questions (
    questionnaire_question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    questionnaire_id UUID NOT NULL REFERENCES public.questionnaires(questionnaire_id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES public.clarification_questions(question_id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (questionnaire_id, question_id)
);

-- 7. CLIENT RESPONSES
CREATE TABLE public.client_responses (
    response_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    questionnaire_question_id UUID NOT NULL REFERENCES public.questionnaire_questions(questionnaire_question_id) ON DELETE CASCADE,
    answer TEXT NOT NULL,
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 8. PROJECT BRIEFS
CREATE TABLE public.project_briefs (
    brief_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES public.projects(project_id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL DEFAULT 1 CHECK (version_number > 0),
    brief_content JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (project_id, version_number)
);

-- ==========================================
-- INDEXES
-- ==========================================

CREATE INDEX idx_projects_owner
ON public.projects(owner_id);

CREATE INDEX idx_requirements_project
ON public.requirements(project_id);

CREATE INDEX idx_requirements_status
ON public.requirements(status);

CREATE INDEX idx_deliverables_project
ON public.deliverables(project_id);

CREATE INDEX idx_questions_project
ON public.clarification_questions(project_id);

CREATE INDEX idx_questionnaires_project
ON public.questionnaires(project_id);

CREATE INDEX idx_questionnaire_questions_question
ON public.questionnaire_questions(question_id);

CREATE INDEX idx_project_briefs_project
ON public.project_briefs(project_id);

-- ==========================================
-- ENABLE ROW LEVEL SECURITY
-- ==========================================

ALTER TABLE public.projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.requirements ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.deliverables ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.clarification_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questionnaires ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questionnaire_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.client_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_briefs ENABLE ROW LEVEL SECURITY;

-- PROJECT POLICIES
CREATE POLICY "Users can manage their own projects"
ON public.projects
FOR ALL
TO authenticated
USING (auth.uid() = owner_id)
WITH CHECK (auth.uid() = owner_id);

-- CHILD TABLE POLICIES
CREATE POLICY "Users can manage their own requirements"
ON public.requirements
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = requirements.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = requirements.project_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own deliverables"
ON public.deliverables
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = deliverables.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = deliverables.project_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own questions"
ON public.clarification_questions
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = clarification_questions.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = clarification_questions.project_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own questionnaires"
ON public.questionnaires
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = questionnaires.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = questionnaires.project_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own questionnaire links"
ON public.questionnaire_questions
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.questionnaires q
        JOIN public.projects p ON p.project_id = q.project_id
        WHERE q.questionnaire_id = questionnaire_questions.questionnaire_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.questionnaires q
        JOIN public.projects p ON p.project_id = q.project_id
        WHERE q.questionnaire_id = questionnaire_questions.questionnaire_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own responses"
ON public.client_responses
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_questions qq
        JOIN public.questionnaires q ON q.questionnaire_id = qq.questionnaire_id
        JOIN public.projects p ON p.project_id = q.project_id
        WHERE qq.questionnaire_question_id = client_responses.questionnaire_question_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_questions qq
        JOIN public.questionnaires q ON q.questionnaire_id = qq.questionnaire_id
        JOIN public.projects p ON p.project_id = q.project_id
        WHERE qq.questionnaire_question_id = client_responses.questionnaire_question_id
        AND p.owner_id = auth.uid()
    )
);

CREATE POLICY "Users can manage their own briefs"
ON public.project_briefs
FOR ALL TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = project_briefs.project_id
        AND p.owner_id = auth.uid()
    )
)
WITH CHECK (
    EXISTS (
        SELECT 1 FROM public.projects p
        WHERE p.project_id = project_briefs.project_id
        AND p.owner_id = auth.uid()
    )
);