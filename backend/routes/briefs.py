from flask import Blueprint, jsonify, g, send_file, request
from io import BytesIO
from werkzeug.utils import secure_filename

from middleware.auth_middleware import require_auth
from services.supabase_service import get_authenticated_supabase_client
from services.analysis_service import get_saved_project_analysis
from services.pdf_service import generate_project_brief_pdf
from services.gemini_service import generate_brief_update_from_client_responses


briefs_bp = Blueprint("briefs", __name__)


# ==========================================
# GET LATEST SAVED PROJECT BRIEF
# ==========================================

@briefs_bp.route(
    "/api/projects/<project_id>/brief",
    methods=["GET"]
)
@require_auth
def get_project_brief(project_id):

    try:

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        response = (
            supabase.table("project_briefs")
            .select("*")
            .eq("project_id", project_id)
            .order("version_number", desc=True)
            .limit(1)
            .execute()
        )

        briefs = response.data or []

        if not briefs:

            return jsonify({
                "status": "success",
                "message": "No edited brief exists yet.",
                "brief": None
            }), 200

        return jsonify({
            "status": "success",
            "brief": briefs[0]
        }), 200

    except Exception as error:

        print("GET PROJECT BRIEF ERROR:", repr(error))

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve project brief."
        }), 500


# ==========================================
# SAVE EDITED PROJECT BRIEF
# ==========================================

@briefs_bp.route(
    "/api/projects/<project_id>/brief",
    methods=["PUT"]
)
@require_auth
def save_project_brief(project_id):

    try:

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        data = request.get_json(silent=True)

        if not data or not isinstance(data.get("brief_content"), dict):

            return jsonify({
                "status": "error",
                "message": "Valid brief content is required."
            }), 400

        # Verify project ownership through RLS
        project_response = (
            supabase.table("projects")
            .select("project_id")
            .eq("project_id", project_id)
            .maybe_single()
            .execute()
        )

        if not project_response.data:

            return jsonify({
                "status": "error",
                "message": "Project not found."
            }), 404

        # Find latest version
        version_response = (
            supabase.table("project_briefs")
            .select("version_number")
            .eq("project_id", project_id)
            .order("version_number", desc=True)
            .limit(1)
            .execute()
        )

        versions = version_response.data or []

        latest_version = (
            versions[0]["version_number"]
            if versions else 0
        )

        new_version = latest_version + 1

        # Save a new version
        save_response = (
            supabase.table("project_briefs")
            .insert({
                "project_id": project_id,
                "version_number": new_version,
                "brief_content": data["brief_content"]
            })
            .execute()
        )

        saved_brief = save_response.data[0]

        return jsonify({
            "status": "success",
            "message": "Project brief saved successfully.",
            "brief": saved_brief
        }), 201

    except Exception as error:

        print("SAVE PROJECT BRIEF ERROR:", repr(error))

        return jsonify({
            "status": "error",
            "message": "Unable to save project brief."
        }), 500


# ==========================================
# DOWNLOAD PROJECT BRIEF PDF
# ==========================================

@briefs_bp.route(
    "/api/projects/<project_id>/brief/pdf",
    methods=["GET"]
)
@require_auth
def download_project_brief(project_id):

    try:
        supabase = get_authenticated_supabase_client(g.access_token)

        # Retrieve project information
        response = (
            supabase.table("projects")
            .select("*")
            .eq("project_id", project_id)
            .maybe_single()
            .execute()
        )

        project = response.data

        if not project:
            return jsonify({
                "status": "error",
                "message": "Project not found."
            }), 404

        # Retrieve original AI analysis
        original_analysis = get_saved_project_analysis(
            project_id,
            g.access_token
        )

        if not original_analysis:
            return jsonify({
                "status": "error",
                "message": "Project analysis not found."
            }), 404

        # Start with the original AI analysis
        analysis = dict(original_analysis)

        # Retrieve the latest saved editable brief
        saved_response = (
            supabase.table("project_briefs")
            .select("*")
            .eq("project_id", project_id)
            .order("version_number", desc=True)
            .limit(1)
            .execute()
        )

        saved_briefs = saved_response.data or []

        # Merge saved edits with the original analysis.
        # Original fields remain available if they are absent
        # from the saved editable brief.
        if saved_briefs:

            saved_content = saved_briefs[0].get("brief_content") or {}

            if isinstance(saved_content, dict):
                analysis.update(saved_content)

        # Generate PDF
        pdf_data = generate_project_brief_pdf(
            project,
            analysis
        )

        filename = secure_filename(
            project.get("project_name", "Project_Brief")
        )

        filename = filename or "Project_Brief"

        return send_file(
            BytesIO(pdf_data),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"{filename}.pdf"
        )

    except Exception as error:

        print("PDF GENERATION ERROR:", repr(error))

        return jsonify({
            "status": "error",
            "message": "Unable to generate project brief PDF."
        }), 500
# ==========================================
# GENERATE BRIEF UPDATE USING CLIENT RESPONSES
# ==========================================

@briefs_bp.route(
    "/api/projects/<project_id>/brief/update-from-responses",
    methods=["POST"]
)
@require_auth
def update_brief_from_client_responses(project_id):

    try:

        supabase = get_authenticated_supabase_client(
            g.access_token
        )

        # --------------------------------------
        # STEP 1: VERIFY PROJECT OWNERSHIP
        # --------------------------------------

        project_response = (
            supabase.table("projects")
            .select(
                "project_id, project_name, original_request"
            )
            .eq("project_id", project_id)
            .limit(1)
            .execute()
        )

        if not project_response.data:

            return jsonify({
                "status": "error",
                "message": "Project not found or access denied."
            }), 404

        project = project_response.data[0]

        # --------------------------------------
        # STEP 2: RETRIEVE CURRENT BRIEF
        # --------------------------------------

        brief_response = (
            supabase.table("project_briefs")
            .select("brief_content, version_number")
            .eq("project_id", project_id)
            .order("version_number", desc=True)
            .limit(1)
            .execute()
        )

        if brief_response.data:

            current_brief = (
                brief_response.data[0]["brief_content"] or {}
            )

        else:

            current_brief = get_saved_project_analysis(
                project_id,
                g.access_token
            )

        # --------------------------------------
        # STEP 3: RETRIEVE CLIENT RESPONSE MAPPINGS
        # --------------------------------------

        mappings_response = (
            supabase.table("questionnaire_form_items")
            .select("*")
            .eq("project_id", project_id)
            .execute()
        )

        mappings = mappings_response.data or []

        if not mappings:

            return jsonify({
                "status": "error",
                "message": "No client clarification form questions were found."
            }), 400

        form_item_ids = [
            item["form_item_id"]
            for item in mappings
        ]

        # --------------------------------------
        # STEP 4: RETRIEVE IMPORTED CLIENT ANSWERS
        # --------------------------------------

        responses_response = (
            supabase.table("client_responses")
            .select("*")
            .in_(
                "questionnaire_form_item_id",
                form_item_ids
            )
            .order("submitted_at")
            .execute()
        )

        saved_responses = responses_response.data or []

        if not saved_responses:

            return jsonify({
                "status": "error",
                "message": "No client responses are available to update the brief."
            }), 400

        # --------------------------------------
        # STEP 5: CONNECT ANSWERS TO QUESTIONS
        # --------------------------------------

        mapping_lookup = {
            str(item["form_item_id"]): item
            for item in mappings
        }

        client_responses = []

        for answer in saved_responses:

            mapping = mapping_lookup.get(
                str(answer.get("questionnaire_form_item_id"))
            )

            if not mapping:
                continue

            answer_text = (
                answer.get("answer") or ""
            ).strip()

            if not answer_text:
                continue

            client_responses.append({

                "question": mapping.get(
                    "question_title"
                ),

                "answer": answer_text,

                "item_type": mapping.get(
                    "item_type"
                ),

                "feature_name": mapping.get(
                    "feature_name"
                ),

                "submitted_at": answer.get(
                    "submitted_at"
                )

            })

        if not client_responses:

            return jsonify({
                "status": "error",
                "message": "No usable client answers were found."
            }), 400

        # --------------------------------------
        # STEP 6: PRESERVE EXISTING OPTIONAL DATA
        # --------------------------------------

        original_analysis = get_saved_project_analysis(
            project_id,
            g.access_token
        )

        preserved_vague_terms = (
            current_brief.get("vague_terms")
            if "vague_terms" in current_brief
            else original_analysis.get("vague_terms", [])
        )

        preserved_developer_suggestions = (
            current_brief.get("developer_suggestions")
            if "developer_suggestions" in current_brief
            else original_analysis.get("developer_suggestions", [])
        )

        # --------------------------------------
        # STEP 7: GENERATE AI PROPOSAL
        # --------------------------------------

        ai_result = generate_brief_update_from_client_responses(

            project_name=project.get("project_name", ""),

            original_request=project.get(
                "original_request", ""
            ),

            current_brief=current_brief,

            client_responses=client_responses

        )

        proposed_brief = ai_result.model_dump(
            mode="json"
        )

        # Preserve information that this update should not rewrite.
        proposed_brief["vague_terms"] = preserved_vague_terms

        proposed_brief["developer_suggestions"] = (
            preserved_developer_suggestions
        )

        # --------------------------------------
        # STEP 8: RETURN PROPOSAL WITHOUT SAVING
        # --------------------------------------

        return jsonify({

            "status": "success",

            "message": "AI brief update generated successfully.",

            "proposed_brief": proposed_brief,

            "changes": [
                change.model_dump(mode="json")
                for change in ai_result.changes
            ],

            "responses_used": len(client_responses)

        }), 200

    except Exception as error:

        import logging

        logging.exception(
            "Client-response brief update failed."
        )

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 500