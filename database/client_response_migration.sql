-- ============================================================
-- BRIEFREADY: CLIENT RESPONSE INTEGRATION
-- Round 3 - Improvement 2
-- ============================================================

BEGIN;

-- ============================================================
-- 1. CREATE GOOGLE FORM QUESTION MAPPING TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS public.questionnaire_form_items (

    form_item_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL,

    questionnaire_id UUID NOT NULL,

    google_item_id TEXT NOT NULL,

    google_question_id TEXT NOT NULL,

    item_type TEXT NOT NULL CHECK (
        item_type IN (
            'CLARIFICATION',
            'SUGGESTION_DECISION',
            'SUGGESTION_COMMENT'
        )
    ),

    clarification_question_id UUID,

    feature_name TEXT,

    question_title TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_questionnaire_google_question
        UNIQUE (questionnaire_id, google_question_id),

    CONSTRAINT uq_questionnaire_form_item
        UNIQUE (questionnaire_id, google_item_id),

    CONSTRAINT fk_form_item_questionnaire
        FOREIGN KEY (project_id, questionnaire_id)
        REFERENCES public.questionnaires (project_id, questionnaire_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_form_item_clarification_question
        FOREIGN KEY (project_id, clarification_question_id)
        REFERENCES public.clarification_questions (project_id, question_id)
        ON DELETE RESTRICT
);

-- ============================================================
-- 2. ADD RESPONSE TRACKING COLUMNS
-- ============================================================

-- Retain the existing column for backward compatibility.
-- Make it nullable so Google Form responses can use the
-- new questionnaire_form_item_id relationship.

ALTER TABLE public.client_responses
ALTER COLUMN questionnaire_question_id DROP NOT NULL;

ALTER TABLE public.client_responses
ADD COLUMN IF NOT EXISTS questionnaire_form_item_id UUID;

ALTER TABLE public.client_responses
ADD COLUMN IF NOT EXISTS google_response_id TEXT;

ALTER TABLE public.client_responses
ADD COLUMN IF NOT EXISTS imported_at TIMESTAMPTZ;

-- ============================================================
-- 3. CONNECT CLIENT RESPONSES TO GOOGLE FORM ITEMS
-- ============================================================

DO $$
BEGIN

    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_client_response_form_item'
          AND conrelid = 'public.client_responses'::regclass
    ) THEN

        ALTER TABLE public.client_responses
        ADD CONSTRAINT fk_client_response_form_item
        FOREIGN KEY (questionnaire_form_item_id)
        REFERENCES public.questionnaire_form_items (form_item_id)
        ON DELETE CASCADE;

    END IF;

END $$;

-- ============================================================
-- 4. PREVENT DUPLICATE GOOGLE RESPONSE IMPORTS
-- ============================================================

CREATE UNIQUE INDEX IF NOT EXISTS
uq_client_response_google_import
ON public.client_responses (
    questionnaire_form_item_id,
    google_response_id
)
WHERE google_response_id IS NOT NULL
  AND questionnaire_form_item_id IS NOT NULL;

-- ============================================================
-- 5. CREATE INDEXES FOR FASTER LOOKUPS
-- ============================================================

CREATE INDEX IF NOT EXISTS
idx_form_items_questionnaire
ON public.questionnaire_form_items (questionnaire_id);

CREATE INDEX IF NOT EXISTS
idx_form_items_project
ON public.questionnaire_form_items (project_id);

CREATE INDEX IF NOT EXISTS
idx_client_responses_form_item
ON public.client_responses (questionnaire_form_item_id);

CREATE INDEX IF NOT EXISTS
idx_client_responses_imported_at
ON public.client_responses (imported_at);

-- ============================================================
-- 6. ENABLE ROW LEVEL SECURITY
-- ============================================================

ALTER TABLE public.questionnaire_form_items
ENABLE ROW LEVEL SECURITY;

-- ============================================================
-- 7. QUESTION MAPPING OWNERSHIP POLICY
-- ============================================================

DROP POLICY IF EXISTS
"project owners can manage form items"
ON public.questionnaire_form_items;

CREATE POLICY
"project owners can manage form items"
ON public.questionnaire_form_items

FOR ALL

USING (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaire_form_items.project_id
          AND p.owner_id = (SELECT auth.uid())
    )
)

WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.projects p
        WHERE p.project_id = questionnaire_form_items.project_id
          AND p.owner_id = (SELECT auth.uid())
    )
);

-- ============================================================
-- 8. CLIENT RESPONSE OWNERSHIP POLICY
-- ============================================================

DROP POLICY IF EXISTS
"project owners can manage imported client responses"
ON public.client_responses;

CREATE POLICY
"project owners can manage imported client responses"
ON public.client_responses

FOR ALL

USING (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_form_items fi
        JOIN public.projects p
          ON p.project_id = fi.project_id
        WHERE fi.form_item_id =
              client_responses.questionnaire_form_item_id
          AND p.owner_id = (SELECT auth.uid())
    )
)

WITH CHECK (
    EXISTS (
        SELECT 1
        FROM public.questionnaire_form_items fi
        JOIN public.projects p
          ON p.project_id = fi.project_id
        WHERE fi.form_item_id =
              client_responses.questionnaire_form_item_id
          AND p.owner_id = (SELECT auth.uid())
    )
);

COMMIT;

-- ============================================================
-- MIGRATION COMPLETE
-- ============================================================