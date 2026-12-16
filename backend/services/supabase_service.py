from supabase import create_client, ClientOptions
from config.settings import Config


def get_supabase_client(flow_type=None):

    if not Config.SUPABASE_URL:
        raise ValueError("SUPABASE_URL is missing from the environment.")

    if not Config.SUPABASE_ANON_KEY:
        raise ValueError("SUPABASE_ANON_KEY is missing from the environment.")

    options = None

    if flow_type:
        options = ClientOptions(flow_type=flow_type)

    supabase = create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_ANON_KEY,
        options=options
    )

    return supabase


def get_authenticated_supabase_client(access_token):

    if not access_token:
        raise ValueError("User access token is required.")

    supabase = get_supabase_client()

    supabase.postgrest.auth(access_token)

    return supabase


def get_supabase_admin_client():

    if not Config.SUPABASE_URL:
        raise ValueError("SUPABASE_URL is missing from the environment.")

    if not Config.SUPABASE_SERVICE_ROLE_KEY:
        raise ValueError("SUPABASE_SERVICE_ROLE_KEY is missing from the environment.")

    return create_client(
        Config.SUPABASE_URL,
        Config.SUPABASE_SERVICE_ROLE_KEY
    )
