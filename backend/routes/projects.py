import logging

from flask import Blueprint, request, jsonify, g

from middleware.auth_middleware import require_auth
from services.supabase_service import get_authenticated_supabase_client


logger = logging.getLogger(__name__)

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")


# ==========================================
# CREATE PROJECT
# ==========================================

@projects_bp.route("", methods=["POST"])
@require_auth
def create_project():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid project information is required."
        }), 400

    project_name = data.get("project_name")
    original_request = data.get("original_request")

    if not isinstance(project_name, str) or not isinstance(original_request, str):
        return jsonify({
            "status": "error",
            "message": "Project name and project request must be valid text."
        }), 400

    project_name = project_name.strip()
    original_request = original_request.strip()

    if not project_name or not original_request:
        return jsonify({
            "status": "error",
            "message": "Project name and project request are required."
        }), 400

    if len(project_name) > 255:
        return jsonify({
            "status": "error",
            "message": "Project name must not exceed 255 characters."
        }), 400

    try:

        supabase = get_authenticated_supabase_client(g.access_token)

        result = supabase.table("projects").insert({
            "owner_id": str(g.current_user.id),
            "project_name": project_name,
            "original_request": original_request,
            "analysis_status": "PENDING"
        }).execute()

        return jsonify({
            "status": "success",
            "message": "Project created successfully.",
            "project": result.data[0]
        }), 201

    except Exception:

        logger.exception("Project creation failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to create project."
        }), 500


# ==========================================
# GET ALL PROJECTS
# ==========================================

@projects_bp.route("", methods=["GET"])
@require_auth
def get_projects():

    try:

        supabase = get_authenticated_supabase_client(g.access_token)

        result = (
            supabase.table("projects")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        projects = result.data or []

        return jsonify({
            "status": "success",
            "message": "Projects retrieved successfully.",
            "projects": projects,
            "count": len(projects)
        }), 200

    except Exception:

        logger.exception("Project retrieval failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve projects."
        }), 500


# ==========================================
# GET SINGLE PROJECT
# ==========================================

@projects_bp.route("/<project_id>", methods=["GET"])
@require_auth
def get_project(project_id):

    try:

        supabase = get_authenticated_supabase_client(g.access_token)

        result = (
            supabase.table("projects")
            .select("*")
            .eq("project_id", project_id)
            .limit(1)
            .execute()
        )

        if not result.data:

            return jsonify({
                "status": "error",
                "message": "Project not found."
            }), 404

        return jsonify({
            "status": "success",
            "message": "Project retrieved successfully.",
            "project": result.data[0]
        }), 200

    except Exception:

        logger.exception("Single project retrieval failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve project."
        }), 500


# ==========================================
# UPDATE PROJECT
# ==========================================

@projects_bp.route("/<project_id>", methods=["PUT"])
@require_auth
def update_project(project_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid project information is required."
        }), 400

    project_name = data.get("project_name")
    original_request = data.get("original_request")

    if project_name is None and original_request is None:
        return jsonify({
            "status": "error",
            "message": "Provide at least one field to update."
        }), 400

    update_data = {}

    if project_name is not None:

        if not isinstance(project_name, str):
            return jsonify({
                "status": "error",
                "message": "Project name must be valid text."
            }), 400

        project_name = project_name.strip()

        if not project_name:
            return jsonify({
                "status": "error",
                "message": "Project name cannot be empty."
            }), 400

        if len(project_name) > 255:
            return jsonify({
                "status": "error",
                "message": "Project name must not exceed 255 characters."
            }), 400

        update_data["project_name"] = project_name

    if original_request is not None:

        if not isinstance(original_request, str):
            return jsonify({
                "status": "error",
                "message": "Project description must be valid text."
            }), 400

        original_request = original_request.strip()

        if not original_request:
            return jsonify({
                "status": "error",
                "message": "Project description cannot be empty."
            }), 400

        update_data["original_request"] = original_request

    try:

        supabase = get_authenticated_supabase_client(g.access_token)

        result = (
            supabase.table("projects")
            .update(update_data)
            .eq("project_id", project_id)
            .execute()
        )

        if not result.data:

            return jsonify({
                "status": "error",
                "message": "Project not found or you do not have permission to update it."
            }), 404

        return jsonify({
            "status": "success",
            "message": "Project updated successfully.",
            "project": result.data[0]
        }), 200

    except Exception:

        logger.exception("Project update failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to update project."
        }), 500


# ==========================================
# DELETE PROJECT
# ==========================================

@projects_bp.route("/<project_id>", methods=["DELETE"])
@require_auth
def delete_project(project_id):

    try:

        supabase = get_authenticated_supabase_client(g.access_token)

        result = (
            supabase.table("projects")
            .delete()
            .eq("project_id", project_id)
            .execute()
        )

        if not result.data:

            return jsonify({
                "status": "error",
                "message": "Project not found or you do not have permission to delete it."
            }), 404

        return jsonify({
            "status": "success",
            "message": "Project deleted successfully."
        }), 200

    except Exception:

        logger.exception("Project deletion failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to delete project."
        }), 500