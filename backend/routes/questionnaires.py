import logging

from flask import Blueprint, jsonify, g

from middleware.auth_middleware import require_auth
from services.supabase_service import get_authenticated_supabase_client

from services.google_oauth_service import (
    generate_oauth_state,
    store_oauth_state,
    generate_google_authorization_url
)


logger = logging.getLogger(__name__)


questionnaires_bp = Blueprint(
    "questionnaires",
    __name__,
    url_prefix="/api/questionnaires"
)


# ==========================================
# CONNECT GOOGLE ACCOUNT
# ==========================================

@questionnaires_bp.route("/google/connect", methods=["POST"])
@require_auth
def connect_google_account():

    try:
        user_id = str(g.current_user.id)

        state = generate_oauth_state(user_id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # Generate authorization URL and encrypted PKCE verifier.
        authorization_url, encrypted_verifier = (
            generate_google_authorization_url(state)
        )

        # Store OAuth state and encrypted verifier.
        store_oauth_state(
            supabase,
            user_id,
            state,
            encrypted_verifier
        )

        return jsonify({
            "status": "success",
            "authorization_url": authorization_url,
            "message": "Google authorization URL generated successfully."
        }), 200

    except Exception:
        logger.exception(
            "Google account connection initialization failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to start Google account connection."
        }), 500


# ==========================================
# GOOGLE OAUTH CALLBACK
# ==========================================

@questionnaires_bp.route("/google/callback", methods=["GET"])
def google_oauth_callback():

    from flask import request, redirect
    from config.settings import Config

    from services.google_oauth_service import (
        validate_oauth_state,
        consume_oauth_state,
        decrypt_google_token,
        exchange_google_authorization_code,
        encrypt_google_token
    )

    from services.supabase_service import get_supabase_admin_client

    from datetime import datetime, timezone

    frontend_url = Config.FRONTEND_URL.rstrip("/")

    def callback_redirect(status):

        response = redirect(
            f"{frontend_url}/settings.html?google_oauth={status}"
        )

        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"

        return response

    try:

        if request.args.get("error"):
            return callback_redirect("error")

        code = request.args.get("code")
        state = request.args.get("state")

        if not code or not state:
            return callback_redirect("invalid")

        # Validate signed OAuth state.
        state_data = validate_oauth_state(state)

        if not state_data:
            return callback_redirect("invalid")

        user_id = state_data["user_id"]

        supabase = get_supabase_admin_client()

        # Atomically consume state and retrieve encrypted verifier.
        encrypted_verifier = consume_oauth_state(
            supabase,
            user_id,
            state
        )

        if not encrypted_verifier:
            return callback_redirect("invalid")

        # Decrypt the original PKCE verifier.
        code_verifier = decrypt_google_token(
            encrypted_verifier
        )

        # Exchange authorization code using original verifier.
        google_data = exchange_google_authorization_code(
            code,
            state,
            code_verifier
        )

        encrypted_token = encrypt_google_token(
            google_data["refresh_token"]
        )

        # Save Google credentials.
        supabase.table(
            "google_oauth_credentials"
        ).upsert(
            {
                "user_id": user_id,
                "google_account_email": google_data["google_account_email"],
                "encrypted_refresh_token": encrypted_token,
                "scopes": google_data["scopes"],
                "connected_at": datetime.now(timezone.utc).isoformat()
            },
            on_conflict="user_id"
        ).execute()

        return callback_redirect("success")

    except Exception:

        logger.exception("Google OAuth callback failed.")

        return callback_redirect("error")


# ==========================================
# GOOGLE ACCOUNT CONNECTION STATUS
# ==========================================

@questionnaires_bp.route("/google/status", methods=["GET"])
@require_auth
def google_connection_status():

    try:
        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        response = supabase.table(
            "google_oauth_credentials"
        ).select(
            "google_account_email, connected_at"
        ).eq(
            "user_id", user_id
        ).maybe_single().execute()

        # Safely handle an empty or None response.
        data = getattr(response, "data", None) if response else None

        if not data:
            return jsonify({
                "status": "success",
                "connected": False,
                "message": "No Google account connected."
            }), 200

        return jsonify({
            "status": "success",
            "connected": True,
            "google_account_email": data["google_account_email"],
            "connected_at": data["connected_at"]
        }), 200

    except Exception:
        logger.exception(
            "Google connection status check failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve Google connection status."
        }), 500


# ==========================================
# DISCONNECT GOOGLE ACCOUNT
# ==========================================

@questionnaires_bp.route("/google/disconnect", methods=["DELETE"])
@require_auth
def disconnect_google_account():

    try:
        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        supabase.table(
            "google_oauth_credentials"
        ).delete().eq(
            "user_id", user_id
        ).execute()

        return jsonify({
            "status": "success",
            "message": "Google account disconnected successfully."
        }), 200

    except Exception:
        logger.exception(
            "Google account disconnection failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to disconnect Google account."
        }), 500