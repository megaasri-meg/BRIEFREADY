-- =====================================================
-- BRIEFREADY GOOGLE OAUTH MIGRATION
-- =====================================================

-- =====================================================
-- 1. GOOGLE OAUTH CREDENTIALS
-- =====================================================

CREATE TABLE IF NOT EXISTS public.google_oauth_credentials (
    user_id UUID PRIMARY KEY
        REFERENCES auth.users(id) ON DELETE CASCADE,

    google_account_email VARCHAR(255) NOT NULL,

    encrypted_refresh_token TEXT NOT NULL,

    scopes TEXT[] NOT NULL DEFAULT '{}',

    connected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Enable Row Level Security
ALTER TABLE public.google_oauth_credentials
ENABLE ROW LEVEL SECURITY;


-- Recreate owner policy safely
DROP POLICY IF EXISTS google_oauth_owner_policy
ON public.google_oauth_credentials;

CREATE POLICY google_oauth_owner_policy
ON public.google_oauth_credentials
FOR ALL
TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);


-- Prevent anonymous access
REVOKE ALL PRIVILEGES
ON public.google_oauth_credentials FROM anon;


-- Allow authenticated users to access their own records
GRANT SELECT, INSERT, UPDATE, DELETE
ON public.google_oauth_credentials TO authenticated;


-- Recreate timestamp trigger safely
DROP TRIGGER IF EXISTS update_google_oauth_credentials_timestamp
ON public.google_oauth_credentials;

CREATE TRIGGER update_google_oauth_credentials_timestamp
BEFORE UPDATE ON public.google_oauth_credentials
FOR EACH ROW
EXECUTE FUNCTION public.update_updated_at();


-- =====================================================
-- 2. GOOGLE OAUTH STATE TRACKING
-- =====================================================

CREATE TABLE IF NOT EXISTS public.google_oauth_states (
    state_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    state_hash TEXT NOT NULL UNIQUE,

    expires_at TIMESTAMPTZ NOT NULL,

    consumed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Enable Row Level Security
ALTER TABLE public.google_oauth_states
ENABLE ROW LEVEL SECURITY;


-- Recreate owner policy safely
DROP POLICY IF EXISTS google_oauth_states_owner_policy
ON public.google_oauth_states;

CREATE POLICY google_oauth_states_owner_policy
ON public.google_oauth_states
FOR ALL
TO authenticated
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);


-- Prevent anonymous access
REVOKE ALL PRIVILEGES
ON public.google_oauth_states FROM anon;


-- Allow authenticated users to access their own records
GRANT SELECT, INSERT, UPDATE, DELETE
ON public.google_oauth_states TO authenticated;


-- Index for expired state cleanup
CREATE INDEX IF NOT EXISTS idx_google_oauth_states_expiry
ON public.google_oauth_states(expires_at);


-- =====================================================
-- MIGRATION COMPLETE
-- =====================================================
-- =====================================================
-- 3. BACKEND ADMIN ACCESS
-- =====================================================

GRANT ALL PRIVILEGES
ON TABLE public.google_oauth_credentials
TO service_role;

GRANT ALL PRIVILEGES
ON TABLE public.google_oauth_states
TO service_role;
