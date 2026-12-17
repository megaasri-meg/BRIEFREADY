import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    # ==========================================
    # APPLICATION CONFIGURATION
    # ==========================================

    SECRET_KEY = os.getenv("SECRET_KEY")

    PORT = int(os.getenv("PORT", 5000))

    DEBUG = os.getenv(
        "FLASK_DEBUG",
        "False"
    ).lower() == "true"

    # ==========================================
    # SUPABASE CONFIGURATION
    # ==========================================

    SUPABASE_URL = os.getenv("SUPABASE_URL")

    SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

    SUPABASE_SERVICE_ROLE_KEY = os.getenv(
        "SUPABASE_SERVICE_ROLE_KEY"
    )

    # ==========================================
    # GEMINI CONFIGURATION
    # ==========================================

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # ==========================================
    # GOOGLE FORMS OAUTH CONFIGURATION
    # ==========================================

    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

    GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

    GOOGLE_TOKEN_ENCRYPTION_KEY = os.getenv(
        "GOOGLE_TOKEN_ENCRYPTION_KEY"
    )

    # ==========================================
    # FRONTEND CONFIGURATION
    # ==========================================

    FRONTEND_URL = os.getenv(
        "FRONTEND_URL",
        "http://127.0.0.1:5500"
    )