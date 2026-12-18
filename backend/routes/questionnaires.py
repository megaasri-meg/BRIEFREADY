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
    create_client_clarification_form,
    retrieve_existing_form_questions,
    build_clarification_questions,
    build_developer_suggestion_questions,
    retrieve_google_form_responses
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

        data = getattr(
            response,
            "data",
            None
        ) if response else None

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
        # MAP CLARIFICATION QUESTIONS TO DB
        # ----------------------------------

        question_response = supabase.table(
            "clarification_questions"
        ).select(
            "question_id, question_text"
        ).eq(
            "project_id", project_id
        ).execute()

        database_questions = getattr(
            question_response,
            "data",
            None
        ) or []

        question_lookup = {
            " ".join(
                record["question_text"].split()
            ).casefold(): record["question_id"]

            for record in database_questions
        }

        for question in clarification_questions:

            if not isinstance(question, dict):
                continue

            question_text = str(
                question.get("question_text", "")
            )

            normalized_text = " ".join(
                question_text.split()
            ).casefold()

            question["question_id"] = question_lookup.get(
                normalized_text
            )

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
        # STEP 4: CHECK FOR EXISTING FORM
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
            "generated_at",
            desc=True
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
        # STEP 6: SAVE FORM DETAILS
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
        # SAVE GOOGLE FORM QUESTION MAPPINGS
        # ----------------------------------

        question_mappings = form_data.get(
            "question_mappings",
            []
        )

        mapping_records = []

        for mapping in question_mappings:

            mapping_records.append({
                "project_id": project_id,
                "questionnaire_id": saved_questionnaire.get(
                    "questionnaire_id"
                ),
                "google_item_id": mapping["google_item_id"],
                "google_question_id": mapping["google_question_id"],
                "item_type": mapping["item_type"],
                "clarification_question_id": mapping.get(
                    "clarification_question_id"
                ),
                "feature_name": mapping.get("feature_name"),
                "question_title": mapping["question_title"]
            })

        if mapping_records:

            supabase.table(
                "questionnaire_form_items"
            ).insert(
                mapping_records
            ).execute()

        # ----------------------------------
        # STEP 7: RETURN FORM DETAILS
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


# ==========================================
# BACKFILL EXISTING GOOGLE FORM MAPPINGS
# ==========================================

@questionnaires_bp.route(
    "/google-forms/backfill-mappings",
    methods=["POST"]
)
@require_auth
def backfill_existing_google_form_mappings():

    try:

        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # ----------------------------------
        # STEP 1: GET GOOGLE CREDENTIALS
        # ----------------------------------

        google_response = supabase.table(
            "google_oauth_credentials"
        ).select(
            "encrypted_refresh_token"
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
                "message": "Connect your Google account first."
            }), 400

        encrypted_refresh_token = google_data.get(
            "encrypted_refresh_token"
        )

        if not encrypted_refresh_token:

            return jsonify({
                "status": "error",
                "message": "Google credentials are missing."
            }), 400

        # ----------------------------------
        # STEP 2: GET EXISTING FORMS
        # ----------------------------------

        forms_response = supabase.table(
            "questionnaires"
        ).select(
            "questionnaire_id, project_id, google_form_id, title"
        ).eq(
            "is_active", True
        ).not_.is_(
            "google_form_id",
            "null"
        ).execute()

        questionnaires = getattr(
            forms_response,
            "data",
            None
        ) or []

        if not questionnaires:

            return jsonify({
                "status": "success",
                "message": "No existing Google Forms were found.",
                "summary": {
                    "forms_processed": 0,
                    "mappings_created": 0,
                    "questions_skipped": 0
                }
            }), 200

        # ----------------------------------
        # STEP 3: INITIALIZE COUNTERS
        # ----------------------------------

        forms_processed = 0
        mappings_created = 0
        questions_skipped = 0

        form_results = []

        # ----------------------------------
        # STEP 4: PROCESS EACH FORM
        # ----------------------------------

        for questionnaire in questionnaires:

            questionnaire_id = questionnaire.get(
                "questionnaire_id"
            )

            project_id = questionnaire.get(
                "project_id"
            )

            form_id = questionnaire.get(
                "google_form_id"
            )

            try:

                # Get latest saved brief.

                brief_response = supabase.table(
                    "project_briefs"
                ).select(
                    "brief_content"
                ).eq(
                    "project_id",
                    project_id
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

                    form_results.append({
                        "questionnaire_id": questionnaire_id,
                        "status": "skipped",
                        "reason": "No saved project brief found."
                    })

                    continue

                brief_content = brief_records[0].get(
                    "brief_content"
                ) or {}

                clarification_questions = (
                    brief_content.get("clarification_questions") or []
                )

                developer_suggestions = (
                    brief_content.get("developer_suggestions") or []
                )

                # Match clarification questions with database IDs.

                question_response = supabase.table(
                    "clarification_questions"
                ).select(
                    "question_id, question_text"
                ).eq(
                    "project_id",
                    project_id
                ).execute()

                database_questions = getattr(
                    question_response,
                    "data",
                    None
                ) or []

                question_lookup = {
                    " ".join(
                        str(record["question_text"]).split()
                    ).casefold(): record["question_id"]

                    for record in database_questions
                }

                for question in clarification_questions:

                    if not isinstance(question, dict):
                        continue

                    normalized_text = " ".join(
                        str(
                            question.get("question_text", "")
                        ).split()
                    ).casefold()

                    question["question_id"] = question_lookup.get(
                        normalized_text
                    )

                # Reconstruct expected mapping metadata.

                _, clarification_metadata = (
                    build_clarification_questions(
                        clarification_questions
                    )
                )

                _, suggestion_metadata = (
                    build_developer_suggestion_questions(
                        developer_suggestions
                    )
                )

                expected_metadata = (
                    clarification_metadata + suggestion_metadata
                )

                # Build normalized title lookup.

                metadata_lookup = {}

                for metadata in expected_metadata:

                    normalized_title = " ".join(
                        metadata["question_title"].split()
                    ).casefold()

                    metadata_lookup[normalized_title] = metadata

                # Retrieve actual Google Form questions.

                google_questions = retrieve_existing_form_questions(
                    encrypted_refresh_token,
                    form_id
                )

                # Get existing mappings.

                existing_mapping_response = supabase.table(
                    "questionnaire_form_items"
                ).select(
                    "google_question_id"
                ).eq(
                    "questionnaire_id",
                    questionnaire_id
                ).execute()

                existing_mapping_records = getattr(
                    existing_mapping_response,
                    "data",
                    None
                ) or []

                existing_question_ids = {
                    record["google_question_id"]
                    for record in existing_mapping_records
                }

                mapping_records = []

                # Match and prepare missing mappings.

                for google_question in google_questions:

                    google_question_id = google_question.get(
                        "google_question_id"
                    )

                    normalized_title = " ".join(
                        str(
                            google_question.get("question_title", "")
                        ).split()
                    ).casefold()

                    metadata = metadata_lookup.get(
                        normalized_title
                    )

                    if not metadata:

                        questions_skipped += 1
                        continue

                    if google_question_id in existing_question_ids:
                        continue

                    mapping_records.append({
                        "project_id": project_id,
                        "questionnaire_id": questionnaire_id,
                        "google_item_id": google_question["google_item_id"],
                        "google_question_id": google_question_id,
                        "item_type": metadata["item_type"],
                        "clarification_question_id": (
                            metadata.get("clarification_question_id")
                        ),
                        "feature_name": metadata.get("feature_name"),
                        "question_title": metadata["question_title"]
                    })

                    existing_question_ids.add(
                        google_question_id
                    )

                # Insert missing mappings.

                if mapping_records:

                    supabase.table(
                        "questionnaire_form_items"
                    ).insert(
                        mapping_records
                    ).execute()

                    mappings_created += len(
                        mapping_records
                    )

                forms_processed += 1

                form_results.append({
                    "questionnaire_id": questionnaire_id,
                    "form_id": form_id,
                    "status": "success",
                    "questions_retrieved": len(google_questions),
                    "mappings_created": len(mapping_records)
                })

            except Exception as form_error:

                logger.exception(
                    "Mapping backfill failed for questionnaire %s",
                    questionnaire_id
                )

                form_results.append({
                    "questionnaire_id": questionnaire_id,
                    "form_id": form_id,
                    "status": "error",
                    "reason": str(form_error)
                })

        # ----------------------------------
        # STEP 5: RETURN SUMMARY
        # ----------------------------------

        return jsonify({
            "status": "success",
            "message": "Google Form mapping backfill completed.",
            "summary": {
                "total_forms_found": len(questionnaires),
                "forms_processed": forms_processed,
                "mappings_created": mappings_created,
                "questions_skipped": questions_skipped
            },
            "forms": form_results
        }), 200

    except Exception:

        logger.exception(
            "Google Form mapping backfill failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to backfill Google Form mappings."
        }), 500


# ==========================================
# SYNC GOOGLE FORM CLIENT RESPONSES
# ==========================================

@questionnaires_bp.route(
    "/projects/<project_id>/sync-responses",
    methods=["POST"]
)
@require_auth
def sync_google_form_responses(project_id):

    try:

        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # ----------------------------------
        # STEP 1: GET GOOGLE CREDENTIALS
        # ----------------------------------

        google_response = supabase.table(
            "google_oauth_credentials"
        ).select(
            "encrypted_refresh_token"
        ).eq(
            "user_id",
            user_id
        ).maybe_single().execute()

        google_data = getattr(
            google_response,
            "data",
            None
        )

        if not google_data:

            return jsonify({
                "status": "error",
                "message": "Connect your Google account first."
            }), 400

        encrypted_refresh_token = google_data.get(
            "encrypted_refresh_token"
        )

        if not encrypted_refresh_token:

            return jsonify({
                "status": "error",
                "message": "Google credentials are missing."
            }), 400

        # ----------------------------------
        # STEP 2: GET PROJECT FORMS
        # ----------------------------------

        forms_response = supabase.table(
            "questionnaires"
        ).select(
            "questionnaire_id, google_form_id, title"
        ).eq(
            "project_id",
            project_id
        ).eq(
            "is_active",
            True
        ).not_.is_(
            "google_form_id",
            "null"
        ).execute()

        questionnaires = getattr(
            forms_response,
            "data",
            None
        ) or []

        if not questionnaires:

            return jsonify({
                "status": "success",
                "message": "No active Google Forms found.",
                "summary": {
                    "forms_processed": 0,
                    "responses_found": 0,
                    "answers_imported": 0,
                    "duplicates_skipped": 0,
                    "unmapped_answers": 0
                }
            }), 200

        # ----------------------------------
        # STEP 3: INITIALIZE COUNTERS
        # ----------------------------------

        forms_processed = 0
        responses_found = 0
        answers_imported = 0
        duplicates_skipped = 0
        unmapped_answers = 0

        form_results = []

        # ----------------------------------
        # STEP 4: PROCESS EACH FORM
        # ----------------------------------

        for questionnaire in questionnaires:

            questionnaire_id = questionnaire[
                "questionnaire_id"
            ]

            form_id = questionnaire[
                "google_form_id"
            ]

            try:

                # Retrieve Google Form responses.

                google_responses = (
                    retrieve_google_form_responses(
                        encrypted_refresh_token,
                        form_id
                    )
                )

                responses_found += len(
                    google_responses
                )

                # Retrieve question mappings.

                mapping_response = supabase.table(
                    "questionnaire_form_items"
                ).select(
                    "form_item_id, google_question_id, "
                    "question_title, item_type"
                ).eq(
                    "questionnaire_id",
                    questionnaire_id
                ).execute()

                mappings = getattr(
                    mapping_response,
                    "data",
                    None
                ) or []

                mapping_lookup = {
                    mapping["google_question_id"]: mapping
                    for mapping in mappings
                }

                imported_count = 0
                duplicate_count = 0
                unmapped_count = 0

                # ----------------------------------
                # PROCESS EACH CLIENT RESPONSE
                # ----------------------------------

                for google_response in google_responses:

                    google_response_id = (
                        google_response.get("responseId")
                    )

                    if not google_response_id:
                        continue

                    submitted_at = (
                        google_response.get("lastSubmittedTime")
                        or datetime.now(
                            timezone.utc
                        ).isoformat()
                    )

                    answers = (
                        google_response.get("answers") or {}
                    )

                    # ----------------------------------
                    # DEBUG RESPONSE STRUCTURE
                    # ----------------------------------

                    print(
                        "\n========== GOOGLE FORM RESPONSE DEBUG ==========",
                        flush=True
                    )

                    print(
                        "Response ID present:",
                        bool(google_response_id),
                        flush=True
                    )

                    print(
                        "Number of answers:",
                        len(answers),
                        flush=True
                    )

                    for question_id, answer_data in answers.items():

                        print(
                            "Google Question ID:",
                            question_id,
                            flush=True
                        )

                        print(
                            "Available answer keys:",
                            list(answer_data.keys()),
                            flush=True
                        )

                        print(
                            "Text answers:",
                            len(
                                (
                                    answer_data.get("textAnswers") or {}
                                ).get("answers", [])
                            ),
                            flush=True
                        )

                        print(
                            "Choice answers:",
                            len(
                                (
                                    answer_data.get("choiceAnswers") or {}
                                ).get("answers", [])
                            ),
                            flush=True
                        )

                    print(
                        "================================================\n",
                        flush=True
                    )

                    # ----------------------------------
                    # PROCESS EACH ANSWER
                    # ----------------------------------

                    for google_question_id, answer_data in (
                        answers.items()
                    ):

                        mapping = mapping_lookup.get(
                            google_question_id
                        )

                        if not mapping:

                            unmapped_count += 1
                            continue

                        form_item_id = mapping[
                            "form_item_id"
                        ]

                        # ----------------------------------
                        # EXTRACT TEXT ANSWERS
                        # ----------------------------------

                        text_answers = (
                            answer_data.get(
                                "textAnswers", {}
                            ).get(
                                "answers", []
                            )
                        )

                        answer_values = [
                            item.get("value", "")
                            for item in text_answers
                            if item.get("value")
                        ]

                        # ----------------------------------
                        # EXTRACT CHOICE ANSWERS
                        # ----------------------------------

                        if not answer_values:

                            choice_answers = (
                                answer_data.get(
                                    "choiceAnswers", {}
                                ).get(
                                    "answers", []
                                )
                            )

                            answer_values = [
                                item.get("value", "")
                                for item in choice_answers
                                if item.get("value")
                            ]

                        # Skip unanswered questions.

                        if not answer_values:
                            continue

                        answer_text = "\n".join(
                            answer_values
                        )

                        # ----------------------------------
                        # CHECK FOR DUPLICATE IMPORT
                        # ----------------------------------

                        existing_response = supabase.table(
                            "client_responses"
                        ).select(
                            "response_id"
                        ).eq(
                            "questionnaire_form_item_id",
                            form_item_id
                        ).eq(
                            "google_response_id",
                            google_response_id
                        ).limit(1).execute()

                        existing_records = getattr(
                            existing_response,
                            "data",
                            None
                        ) or []

                        if existing_records:

                            duplicate_count += 1
                            continue

                        # ----------------------------------
                        # SAVE CLIENT ANSWER
                        # ----------------------------------

                        supabase.table(
                            "client_responses"
                        ).insert({
                            "questionnaire_form_item_id": (
                                form_item_id
                            ),
                            "answer": answer_text,
                            "google_response_id": (
                                google_response_id
                            ),
                            "submitted_at": submitted_at,
                            "imported_at": datetime.now(
                                timezone.utc
                            ).isoformat()
                        }).execute()

                        imported_count += 1

                # ----------------------------------
                # UPDATE COUNTERS
                # ----------------------------------

                forms_processed += 1

                answers_imported += imported_count

                duplicates_skipped += duplicate_count

                unmapped_answers += unmapped_count

                form_results.append({
                    "questionnaire_id": questionnaire_id,
                    "form_id": form_id,
                    "status": "success",
                    "responses_found": len(google_responses),
                    "answers_imported": imported_count,
                    "duplicates_skipped": duplicate_count,
                    "unmapped_answers": unmapped_count
                })

            except Exception as form_error:

                logger.exception(
                    "Response sync failed for questionnaire %s",
                    questionnaire_id
                )

                form_results.append({
                    "questionnaire_id": questionnaire_id,
                    "form_id": form_id,
                    "status": "error",
                    "reason": str(form_error)
                })

        # ----------------------------------
        # STEP 5: RETURN SUMMARY
        # ----------------------------------

        return jsonify({
            "status": "success",
            "message": "Google Form response sync completed.",
            "summary": {
                "forms_processed": forms_processed,
                "responses_found": responses_found,
                "answers_imported": answers_imported,
                "duplicates_skipped": duplicates_skipped,
                "unmapped_answers": unmapped_answers
            },
            "forms": form_results
        }), 200

    except Exception:

        logger.exception(
            "Google Form response synchronization failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to synchronize client responses."
        }), 500
# ==========================================
# GET IMPORTED CLIENT RESPONSES
# ==========================================

@questionnaires_bp.route(
    "/projects/<project_id>/responses",
    methods=["GET"]
)
@require_auth
def get_client_responses(project_id):

    try:

        user_id = str(g.current_user.id)

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # ----------------------------------
        # STEP 1: VERIFY PROJECT OWNERSHIP
        # ----------------------------------

        project_result = supabase.table(
            "projects"
        ).select(
            "project_id"
        ).eq(
            "project_id",
            project_id
        ).eq(
            "owner_id",
            user_id
        ).limit(1).execute()

        if not project_result.data:

            return jsonify({
                "status": "error",
                "message": "Project not found or access denied."
            }), 404

        # ----------------------------------
        # STEP 2: GET FORM QUESTION MAPPINGS
        # ----------------------------------

        mapping_result = supabase.table(
            "questionnaire_form_items"
        ).select(
            "form_item_id, questionnaire_id, question_title, feature_name, item_type"
        ).eq(
            "project_id",
            project_id
        ).execute()

        mappings = mapping_result.data or []

        client_responses = []

        # ----------------------------------
        # STEP 3: FETCH ANSWERS FOR EACH ITEM
        # ----------------------------------

        for mapping in mappings:

            form_item_id = mapping.get("form_item_id")

            response_result = supabase.table(
                "client_responses"
            ).select(
                "response_id, answer, google_response_id, submitted_at, imported_at"
            ).eq(
                "questionnaire_form_item_id",
                form_item_id
            ).order(
                "submitted_at",
                desc=True
            ).execute()

            for response in response_result.data or []:

                client_responses.append({

                    "response_id": response.get(
                        "response_id"
                    ),

                    "form_item_id": form_item_id,

                    "questionnaire_id": mapping.get(
                        "questionnaire_id"
                    ),

                    "question": mapping.get(
                        "question_title"
                    ),

                    "feature_name": mapping.get(
                        "feature_name"
                    ),

                    "item_type": mapping.get(
                        "item_type"
                    ),

                    "answer": response.get(
                        "answer"
                    ),

                    "google_response_id": response.get(
                        "google_response_id"
                    ),

                    "submitted_at": response.get(
                        "submitted_at"
                    ),

                    "imported_at": response.get(
                        "imported_at"
                    )
                })

        # ----------------------------------
        # STEP 4: RETURN CLIENT RESPONSES
        # ----------------------------------

        client_responses.sort(
            key=lambda item: item.get("submitted_at") or "",
            reverse=True
        )

        return jsonify({

            "status": "success",

            "message": "Client responses retrieved successfully.",

            "total_responses": len(client_responses),

            "responses": client_responses

        }), 200

    except Exception:

        logger.exception(
            "Unable to retrieve client responses."
        )

        return jsonify({

            "status": "error",

            "message": "Unable to retrieve client responses."

        }), 500