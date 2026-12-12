from flask import Blueprint, jsonify, g, send_file, request
from io import BytesIO
from werkzeug.utils import secure_filename

from middleware.auth_middleware import require_auth
from services.supabase_service import get_authenticated_supabase_client
from services.analysis_service import get_saved_project_analysis
from services.pdf_service import generate_project_brief_pdf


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