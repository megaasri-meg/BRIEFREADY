import secrets
import hashlib
from datetime import datetime, timedelta, timezone

from cryptography.fernet import Fernet

from itsdangerous import (
    URLSafeTimedSerializer,
    BadSignature,
    SignatureExpired
)

from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

from config.settings import Config


GOOGLE_SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/forms.body",
    "https://www.googleapis.com/auth/forms.responses.readonly",
    "https://www.googleapis.com/auth/drive.file"
]

# ==========================================
# GOOGLE OAUTH FLOW
# ==========================================

def get_google_flow(state=None):

    client_config = {
        "web": {
            "client_id": Config.GOOGLE_CLIENT_ID,
            "client_secret": Config.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [Config.GOOGLE_REDIRECT_URI]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=GOOGLE_SCOPES,
        state=state,
        autogenerate_code_verifier=True
    )

    flow.redirect_uri = Config.GOOGLE_REDIRECT_URI

    return flow
# ==========================================
# TOKEN ENCRYPTION
# ==========================================

def encrypt_google_token(token):

    encryption_key = Config.GOOGLE_TOKEN_ENCRYPTION_KEY

    if not encryption_key:
        raise ValueError("Google token encryption key is missing.")

    cipher = Fernet(encryption_key.encode())

    encrypted_token = cipher.encrypt(
        token.encode()
    )

    return encrypted_token.decode()


def decrypt_google_token(encrypted_token):

    encryption_key = Config.GOOGLE_TOKEN_ENCRYPTION_KEY

    if not encryption_key:
        raise ValueError("Google token encryption key is missing.")

    cipher = Fernet(encryption_key.encode())

    decrypted_token = cipher.decrypt(
        encrypted_token.encode()
    )

    return decrypted_token.decode()

# ==========================================
# BUILD GOOGLE API CREDENTIALS
# ==========================================

def get_google_api_credentials(encrypted_refresh_token):

    if not encrypted_refresh_token:
        raise ValueError("Google refresh token is missing.")

    refresh_token = decrypt_google_token(
        encrypted_refresh_token
    )

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=Config.GOOGLE_CLIENT_ID,
        client_secret=Config.GOOGLE_CLIENT_SECRET,
        scopes=GOOGLE_SCOPES
    )

    return credentials

# ==========================================
# GENERATE GOOGLE AUTHORIZATION URL
# ==========================================

def generate_google_authorization_url(state):

    if not state:
        raise ValueError("OAuth state is required.")

    flow = get_google_flow(state)

    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )

    if not flow.code_verifier:
        raise ValueError("PKCE code verifier was not generated.")

    encrypted_verifier = encrypt_google_token(
        flow.code_verifier
    )

    return authorization_url, encrypted_verifier


# ==========================================
# EXCHANGE AUTHORIZATION CODE
# ==========================================

def exchange_google_authorization_code(
    code,
    state,
    code_verifier
):

    if not code or not state or not code_verifier:
        raise ValueError(
            "Authorization code, state and PKCE verifier are required."
        )

    flow = get_google_flow(state=state)

    # Restore the original PKCE verifier.
    flow.code_verifier = code_verifier

    # Exchange authorization code for Google credentials.
    flow.fetch_token(code=code)

    credentials = flow.credentials

    if not credentials.refresh_token:
        raise ValueError(
            "Google did not provide a refresh token. "
            "Please reconnect your Google account."
        )

    google_email = get_google_account_email(credentials)

    return {
        "refresh_token": credentials.refresh_token,
        "scopes": credentials.granted_scopes or GOOGLE_SCOPES,
        "google_account_email": google_email
    }


# ==========================================
# GET GOOGLE ACCOUNT EMAIL
# ==========================================

def get_google_account_email(credentials):

    oauth_service = build(
        "oauth2",
        "v2",
        credentials=credentials,
        cache_discovery=False
    )

    user_info = oauth_service.userinfo().get().execute()

    email = user_info.get("email")

    if not email:
        raise ValueError(
            "Unable to identify the connected Google account."
        )

    return email


# ==========================================
# GENERATE OAUTH STATE
# ==========================================

def generate_oauth_state(user_id):

    if not Config.SECRET_KEY:
        raise ValueError("Application secret key is missing.")

    serializer = URLSafeTimedSerializer(
        Config.SECRET_KEY,
        salt="google-oauth-state"
    )

    state = serializer.dumps({
        "user_id": str(user_id),
        "nonce": secrets.token_urlsafe(32)
    })

    return state


# ==========================================
# VALIDATE OAUTH STATE
# ==========================================

def validate_oauth_state(state, max_age=600):

    if not Config.SECRET_KEY:
        raise ValueError("Application secret key is missing.")

    serializer = URLSafeTimedSerializer(
        Config.SECRET_KEY,
        salt="google-oauth-state"
    )

    try:

        data = serializer.loads(
            state,
            max_age=max_age
        )

        if not data.get("user_id") or not data.get("nonce"):
            return None

        return data

    except (BadSignature, SignatureExpired):
        return None


# ==========================================
# STORE OAUTH STATE AND PKCE VERIFIER
# ==========================================

def store_oauth_state(
    supabase,
    user_id,
    state,
    encrypted_code_verifier
):

    if not state or not user_id or not encrypted_code_verifier:
        raise ValueError(
            "User ID, OAuth state and encrypted verifier are required."
        )

    state_hash = hashlib.sha256(
        state.encode()
    ).hexdigest()

    expires_at = (
        datetime.now(timezone.utc) + timedelta(minutes=10)
    ).isoformat()

    response = supabase.table(
        "google_oauth_states"
    ).insert({
        "user_id": str(user_id),
        "state_hash": state_hash,
        "encrypted_code_verifier": encrypted_code_verifier,
        "expires_at": expires_at
    }).execute()

    return response.data or []


# ==========================================
# CONSUME OAUTH STATE AND RETRIEVE VERIFIER
# ==========================================

def consume_oauth_state(supabase, user_id, state):

    if not state or not user_id:
        return None

    state_hash = hashlib.sha256(
        state.encode()
    ).hexdigest()

    current_time = datetime.now(timezone.utc).isoformat()

    response = supabase.table(
        "google_oauth_states"
    ).update({
        "consumed_at": current_time
    }).eq(
        "user_id", str(user_id)
    ).eq(
        "state_hash", state_hash
    ).is_(
        "consumed_at", "null"
    ).gt(
        "expires_at", current_time
    ).select(
        "encrypted_code_verifier"
    ).execute()

    if not response.data:
        return None

    return response.data[0].get("encrypted_code_verifier")