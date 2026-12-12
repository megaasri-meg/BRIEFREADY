import logging

logger = logging.getLogger(__name__)

from services.supabase_service import get_authenticated_supabase_client
from services.gemini_service import generate_project_analysis


# ==========================================
# 1. RETRIEVE PREVIOUSLY SAVED ANALYSIS
# ==========================================

def get_saved_project_analysis(project_id, access_token):

    supabase = get_authenticated_supabase_client(access_token)

    project_response = (
        supabase.table("projects")
        .select("*")
        .eq("project_id", project_id)
        .limit(1)
        .execute()
    )

    if not project_response.data:
        raise ValueError("Project not found.")

    project = project_response.data[0]

    # Retrieve requirements
    requirements_response = (
        supabase.table("requirements")
        .select("*")
        .eq("project_id", project_id)
        .execute()
    )

    # Retrieve deliverables
    deliverables_response = (
        supabase.table("deliverables")
        .select("*")
        .eq("project_id", project_id)
        .execute()
    )

    # Retrieve clarification questions
    questions_response = (
        supabase.table("clarification_questions")
        .select("*")
        .eq("project_id", project_id)
        .execute()
    )

    requirements = []

    for item in requirements_response.data:

        requirements.append({
            "requirement_name": item["requirement_name"],
            "category": item["category"],
            "description": item["description"],
            "status": item["status"],
            "priority": item["priority"],
            "evidence": item.get("evidence"),
            "classification_reason": item["classification_reason"]
        })

    deliverables = []

    for item in deliverables_response.data:

        deliverables.append({
            "title": item["title"],
            "description": item["description"],
            "confirmation_status": item["confirmation_status"]
        })

    clarification_questions = []

    for item in questions_response.data:

        clarification_questions.append({
            "question_text": item["question_text"],
            "purpose": item["purpose"],
            "priority": item["priority"]
        })

    return {
        "project_overview": project.get("project_overview") or "",
        "requirements": requirements,
        "vague_terms": project.get("vague_terms") or [],
        "deliverables": deliverables,
        "clarification_questions": clarification_questions,

        # Retrieve previously saved developer suggestions
        "developer_suggestions": project.get("developer_suggestions") or []
    }


# ==========================================
# 2. GENERATE AND SAVE NEW AI ANALYSIS
# ==========================================

def analyze_and_save_project(project_id, access_token):

    supabase = get_authenticated_supabase_client(access_token)

    try:

        # Retrieve project
        project_response = (
            supabase.table("projects")
            .select("*")
            .eq("project_id", project_id)
            .limit(1)
            .execute()
        )

        if not project_response.data:
            raise ValueError("Project not found.")

        project = project_response.data[0]

        # ==================================
        # GENERATE AI ANALYSIS
        # ==================================

        analysis = generate_project_analysis(
            project["project_name"],
            project["original_request"]
        )

        analysis_data = analysis.model_dump(mode="json")

        # ==================================
        # ATOMIC DATABASE REPLACEMENT
        # ==================================

        rpc_response = supabase.rpc(
            "replace_project_analysis",
            {
                "p_project_id": project_id,
                "p_project_overview": analysis_data["project_overview"],
                "p_vague_terms": analysis_data["vague_terms"],
                "p_requirements": analysis_data["requirements"],
                "p_deliverables": analysis_data["deliverables"],
                "p_questions": analysis_data["clarification_questions"],

                # Save developer suggestions
                "p_developer_suggestions": analysis_data.get(
                    "developer_suggestions", []
                )
            }
        ).execute()

        logger.info("Analysis database replacement completed.")

        return analysis_data

    except Exception as error:

        print(
            "Project analysis service error:",
            str(error)
        )

        # Do not delete or modify previous analysis
        # when regeneration fails.
        #
        # The PostgreSQL function performs all
        # replacement operations atomically.

        raise