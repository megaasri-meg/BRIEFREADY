-- ==========================================
-- GOOGLE FORMS INTEGRATION MIGRATION
-- ==========================================

-- Store Google Form information in existing questionnaires table.

ALTER TABLE public.questionnaires

ADD COLUMN IF NOT EXISTS google_form_id TEXT,

ADD COLUMN IF NOT EXISTS responder_url TEXT,

ADD COLUMN IF NOT EXISTS edit_url TEXT,

ADD COLUMN IF NOT EXISTS generated_at TIMESTAMPTZ;


-- Prevent the same Google Form from being
-- associated with multiple questionnaires.

CREATE UNIQUE INDEX IF NOT EXISTS
uq_questionnaires_google_form_id

ON public.questionnaires(google_form_id)

WHERE google_form_id IS NOT NULL;