import logging
import secrets
import hashlib

from datetime import datetime, timezone

from flask import Blueprint, jsonify, g

from middleware.auth_middleware import require_auth

from services.supabase_service import (
    get_authenticated_supabase_client
)

from services.google_oauth_service import (
    generate_oauth_state,
    store_oauth_state,
    generate_google_authorization_url
)

from services.google_forms_service import (
    create_client_clarification_form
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

        authorization_url, encrypted_verifier = (
            generate_google_authorization_url(state)
        )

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

    from services.supabase_service import (
        get_supabase_admin_client
    )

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

        state_data = validate_oauth_state(state)

        if not state_data:
            return callback_redirect("invalid")

        user_id = state_data["user_id"]

        supabase = get_supabase_admin_client()

        encrypted_verifier = consume_oauth_state(
            supabase,
            user_id,
            state
        )

        if not encrypted_verifier:
            return callback_redirect("invalid")

        code_verifier = decrypt_google_token(
            encrypted_verifier
        )

        google_data = exchange_google_authorization_code(
            code,
            state,
            code_verifier
        )

        encrypted_token = encrypt_google_token(
            google_data["refresh_token"]
        )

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


# ==========================================
# GENERATE CLIENT CLARIFICATION GOOGLE FORM
# ==========================================

@questionnaires_bp.route(
    "/projects/<project_id>/google-form",
    methods=["POST"]
)
@require_auth
def generate_client_clarification_form(project_id):

    try:

        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # ----------------------------------
        # STEP 1: VERIFY PROJECT OWNERSHIP
        # ----------------------------------

        project_response = supabase.table(
            "projects"
        ).select(
            "project_id, project_name, project_overview"
        ).eq(
            "project_id", project_id
        ).maybe_single().execute()

        project = getattr(
            project_response,
            "data",
            None
        )

        if not project:
            return jsonify({
                "status": "error",
                "message": "Project not found or access denied."
            }), 404

        # ----------------------------------
        # STEP 2: GET LATEST SAVED BRIEF
        # ----------------------------------

        brief_response = supabase.table(
            "project_briefs"
        ).select(
            "brief_content, version_number"
        ).eq(
            "project_id", project_id
        ).order(
            "version_number",
            desc=True
        ).limit(1).execute()

        brief_records = getattr(
            brief_response,
            "data",
            None
        ) or []

        if not brief_records:
            return jsonify({
                "status": "error",
                "message": (
                    "Please generate and save the project brief "
                    "before creating a client clarification form."
                )
            }), 400

        brief_content = brief_records[0].get(
            "brief_content"
        ) or {}

        if not isinstance(brief_content, dict):
            return jsonify({
                "status": "error",
                "message": "The saved project brief has an invalid format."
            }), 400

        clarification_questions = (
            brief_content.get("clarification_questions") or []
        )

        developer_suggestions = (
            brief_content.get("developer_suggestions") or []
        )

        if not isinstance(clarification_questions, list):
            return jsonify({
                "status": "error",
                "message": "Invalid clarification questions in saved brief."
            }), 400

        if not isinstance(developer_suggestions, list):
            return jsonify({
                "status": "error",
                "message": "Invalid developer suggestions in saved brief."
            }), 400

        if not clarification_questions and not developer_suggestions:
            return jsonify({
                "status": "error",
                "message": (
                    "The saved brief has no clarification questions "
                    "or developer suggestions to include."
                )
            }), 400

        # ----------------------------------
        # STEP 3: CHECK GOOGLE CONNECTION
        # ----------------------------------

        google_response = supabase.table(
            "google_oauth_credentials"
        ).select(
            "encrypted_refresh_token, google_account_email"
        ).eq(
            "user_id", user_id
        ).maybe_single().execute()

        google_data = getattr(
            google_response,
            "data",
            None
        )

        if not google_data:
            return jsonify({
                "status": "error",
                "message": (
                    "Connect your Google account before "
                    "generating a client clarification form."
                )
            }), 400

        encrypted_refresh_token = google_data.get(
            "encrypted_refresh_token"
        )

        if not encrypted_refresh_token:
            return jsonify({
                "status": "error",
                "message": "Google authentication credentials are missing."
            }), 400
        # ----------------------------------
        # STEP 4: CHECK FOR EXISTING GOOGLE FORM
        # ----------------------------------

        existing_response = supabase.table(
            "questionnaires"
        ).select(
            "questionnaire_id, title, google_form_id, "
            "responder_url, edit_url, generated_at"
        ).eq(
            "project_id", project_id
        ).eq(
            "is_active", True
        ).order(
            "generated_at", desc=True
        ).limit(10).execute()

        existing_records = getattr(
            existing_response,
            "data",
            None
        ) or []

        existing_form = next(
            (
                record for record in existing_records
                if record.get("google_form_id")
                and record.get("responder_url")
            ),
            None
        )

        if existing_form:
            logger.info(
                "Reusing existing Google Form for project %s",
                project_id
            )

            return jsonify({
                "status": "success",
                "message": (
                    "A client clarification form already exists "
                    "for this project."
                ),
                "questionnaire": {
                    "questionnaire_id": existing_form.get(
                        "questionnaire_id"
                    ),
                    "form_id": existing_form.get("google_form_id"),
                    "title": existing_form.get("title"),
                    "responder_url": existing_form.get("responder_url"),
                    "edit_url": existing_form.get("edit_url"),
                    "generated_at": existing_form.get("generated_at"),
                    "google_account_email": google_data.get(
                        "google_account_email"
                    )
                }
            }), 200

        # ----------------------------------
        # STEP 5: CREATE GOOGLE FORM
        # ----------------------------------

        form_data = create_client_clarification_form(
            encrypted_refresh_token=encrypted_refresh_token,
            project_name=project["project_name"],
            project_overview=project.get("project_overview"),
            clarification_questions=clarification_questions,
            developer_suggestions=developer_suggestions
        )


        # ----------------------------------
        # STEP 5: SAVE FORM DETAILS
        # ----------------------------------

        raw_share_token = secrets.token_urlsafe(32)

        share_token_hash = hashlib.sha256(
            raw_share_token.encode("utf-8")
        ).hexdigest()

        generated_at = datetime.now(
            timezone.utc
        ).isoformat()

        questionnaire_response = supabase.table(
            "questionnaires"
        ).insert(
            {
                "project_id": project_id,
                "title": form_data["title"],
                "share_token_hash": share_token_hash,
                "is_active": True,
                "google_form_id": form_data["form_id"],
                "responder_url": form_data["responder_url"],
                "edit_url": form_data["edit_url"],
                "generated_at": generated_at
            }
        ).execute()

        questionnaire_records = getattr(
            questionnaire_response,
            "data",
            None
        ) or []

        if not questionnaire_records:
            raise RuntimeError(
                "Google Form was created, but its database record "
                "could not be saved."
            )

        saved_questionnaire = questionnaire_records[0]

        # ----------------------------------
        # STEP 6: RETURN CLIENT FORM DETAILS
        # ----------------------------------

        return jsonify({
            "status": "success",
            "message": "Client clarification form created successfully.",
            "questionnaire": {
                "questionnaire_id": saved_questionnaire.get(
                    "questionnaire_id"
                ),
                "form_id": form_data["form_id"],
                "title": form_data["title"],
                "responder_url": form_data["responder_url"],
                "edit_url": form_data["edit_url"],
                "question_count": form_data["question_count"],
                "generated_at": generated_at,
                "google_account_email": google_data.get(
                    "google_account_email"
                )
            }
        }), 201

    except Exception:

        logger.exception(
            "Client clarification Google Form generation failed."
        )

        return jsonify({
            "status": "error",
            "message": (
                "Unable to generate the client clarification form. "
                "Please check the backend logs."
            )
        }), 500