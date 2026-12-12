from flask import Blueprint, jsonify, g

from middleware.auth_middleware import require_auth

from services.analysis_service import (
    analyze_and_save_project,
    get_saved_project_analysis
)


analysis_bp = Blueprint(
    "analysis",
    __name__,
    url_prefix="/api/projects"
)


# ==========================================
# GENERATE AND SAVE PROJECT ANALYSIS
# ==========================================

@analysis_bp.route("/<project_id>/analyze", methods=["POST"])
@require_auth
def analyze_project(project_id):

    try:

        analysis = analyze_and_save_project(
            project_id,
            g.access_token
        )

        return jsonify({
            "status": "success",
            "message": "Project requirements analysed successfully.",
            "analysis": analysis
        }), 200

    except ValueError as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 404

    except Exception as error:

        print("Analysis API error:", str(error))

        return jsonify({
            "status": "error",
            "message": "Unable to analyse this project. Please try again."
        }), 500


# ==========================================
# RETRIEVE SAVED PROJECT ANALYSIS
# ==========================================

@analysis_bp.route("/<project_id>/analysis", methods=["GET"])
@require_auth
def get_project_analysis(project_id):

    try:

        analysis = get_saved_project_analysis(
            project_id,
            g.access_token
        )

        return jsonify({
            "status": "success",
            "message": "Saved project analysis retrieved successfully.",
            "analysis": analysis
        }), 200

    except ValueError as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 404

    except Exception as error:

        print("Analysis retrieval API error:", str(error))

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve project analysis."
        }), 500