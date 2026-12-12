from supabase import create_client
from config.settings import Config


def get_supabase_client():

    if not Config.SUPABASE_URL:
        raise ValueError("SUPABASE_URL is missing from the environment.")

    if not Config.SUPABASE_ANON_KEY:
        raise ValueError("SUPABASE_ANON_KEY is missing from the environment.")

    supabase = create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_ANON_KEY
    )

    return supabase


def get_authenticated_supabase_client(access_token):

    if not access_token:
        raise ValueError("User access token is required.")

    supabase = get_supabase_client()

    # Attach the authenticated user's JWT to database requests.
    supabase.postgrest.auth(access_token)

    return supabase