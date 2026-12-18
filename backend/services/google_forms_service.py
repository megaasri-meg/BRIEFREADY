from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from services.google_oauth_service import (
    get_google_api_credentials
)


# ==========================================
# INITIALIZE GOOGLE FORMS API
# ==========================================

def get_google_forms_service(encrypted_refresh_token):

    if not encrypted_refresh_token:
        raise ValueError(
            "Google refresh token is required."
        )

    credentials = get_google_api_credentials(
        encrypted_refresh_token
    )

    return build(
        "forms",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


# ==========================================
# INITIALIZE GOOGLE DRIVE API
# ==========================================

def get_google_drive_service(encrypted_refresh_token):

    if not encrypted_refresh_token:
        raise ValueError(
            "Google refresh token is required."
        )

    credentials = get_google_api_credentials(
        encrypted_refresh_token
    )

    return build(
        "drive",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )


# ==========================================
# ENABLE PUBLIC RESPONDER ACCESS
# ==========================================

def enable_public_responder_access(
    encrypted_refresh_token,
    form_id
):

    drive_service = get_google_drive_service(
        encrypted_refresh_token
    )

    try:

        drive_service.permissions().create(
            fileId=form_id,
            body={
                "type": "anyone",
                "view": "published",
                "role": "reader"
            },
            fields="id"
        ).execute()

        permissions = drive_service.permissions().list(
            fileId=form_id,
            includePermissionsForView="published",
            fields="permissions(id,type,role,view)"
        ).execute()

        public_access_enabled = any(
            permission.get("type") == "anyone"
            and permission.get("role") == "reader"
            and permission.get("view") == "published"
            for permission in permissions.get(
                "permissions", []
            )
        )

        if not public_access_enabled:
            raise RuntimeError(
                "Google Form was created, but public "
                "responder access could not be verified."
            )

        return True

    except HttpError as error:

        raise RuntimeError(
            "Google Form was created, but automatic "
            "public sharing failed. Your Google "
            "Workspace administrator may restrict "
            "external sharing. Please check the "
            "sharing settings or connect an account "
            "that allows public form access. "
            f"Google API error: {error}"
        ) from error


# ==========================================
# PREPARE CLARIFICATION QUESTIONS
# ==========================================

def build_clarification_questions(questions):

    items = []
    mappings = []

    for question in questions or []:

        if isinstance(question, dict):

            question_text = question.get(
                "question_text",
                ""
            )

            purpose = question.get(
                "purpose",
                ""
            )

            priority = question.get(
                "priority",
                ""
            )

            clarification_question_id = (
                question.get("question_id")
                or question.get("clarification_question_id")
            )

        else:

            question_text = str(question)
            purpose = ""
            priority = ""
            clarification_question_id = None

        question_text = str(question_text).strip()

        if not question_text:
            continue

        description_parts = []

        if purpose:
            description_parts.append(
                f"Why we are asking: {purpose}"
            )

        if priority:
            description_parts.append(
                f"Priority: {priority}"
            )

        description = "\n".join(
            description_parts
        )

        item = {
            "title": question_text,
            "questionItem": {
                "question": {
                    "required": False,
                    "textQuestion": {
                        "paragraph": True
                    }
                }
            }
        }

        if description:
            item["description"] = description

        items.append(item)

        mappings.append({
            "item_type": "CLARIFICATION",
            "clarification_question_id": (
                str(clarification_question_id)
                if clarification_question_id
                else None
            ),
            "feature_name": None,
            "question_title": question_text
        })

    return items, mappings


# ==========================================
# PREPARE DEVELOPER SUGGESTIONS
# ==========================================

def build_developer_suggestion_questions(suggestions):

    items = []
    mappings = []

    for suggestion in suggestions or []:

        if not isinstance(suggestion, dict):
            continue

        feature_name = str(
            suggestion.get("feature_name", "")
        ).strip()

        if not feature_name:
            continue

        description = str(
            suggestion.get("description", "")
        ).strip()

        benefit = str(
            suggestion.get("benefit", "")
        ).strip()

        question_title = (
            f"Would you like to include this optional feature: "
            f"{feature_name}?"
        )

        description_parts = []

        if description:
            description_parts.append(description)

        if benefit:
            description_parts.append(
                f"Potential benefit: {benefit}"
            )

        item_description = "\n".join(
            description_parts
        )

        # Suggestion decision question.

        choice_item = {
            "title": question_title,
            "questionItem": {
                "question": {
                    "required": False,
                    "choiceQuestion": {
                        "type": "RADIO",
                        "options": [
                            {"value": "Yes"},
                            {"value": "No"},
                            {"value": "Discuss later"}
                        ],
                        "shuffle": False
                    }
                }
            }
        }

        if item_description:
            choice_item["description"] = item_description

        items.append(choice_item)

        mappings.append({
            "item_type": "SUGGESTION_DECISION",
            "clarification_question_id": None,
            "feature_name": feature_name,
            "question_title": question_title
        })

        # Optional suggestion comment question.

        comment_title = (
            f"Additional comments about "
            f"{feature_name} (optional)"
        )

        comment_item = {
            "title": comment_title,
            "questionItem": {
                "question": {
                    "required": False,
                    "textQuestion": {
                        "paragraph": True
                    }
                }
            }
        }

        items.append(comment_item)

        mappings.append({
            "item_type": "SUGGESTION_COMMENT",
            "clarification_question_id": None,
            "feature_name": feature_name,
            "question_title": comment_title
        })

    return items, mappings


# ==========================================
# EXTRACT GOOGLE QUESTION IDENTIFIERS
# ==========================================

def build_question_mappings(
    final_form,
    item_metadata
):

    google_items = final_form.get(
        "items", []
    ) or []

    if len(google_items) != len(item_metadata):
        raise RuntimeError(
            "Google Form question mapping failed. "
            "The number of generated items does not match "
            "the number of saved question mappings."
        )

    mappings = []

    for google_item, metadata in zip(
        google_items,
        item_metadata
    ):

        google_item_id = google_item.get(
            "itemId"
        )

        question_item = google_item.get(
            "questionItem", {}
        )

        question = question_item.get(
            "question", {}
        )

        google_question_id = question.get(
            "questionId"
        )

        if not google_item_id or not google_question_id:
            raise RuntimeError(
                "Google did not return an item ID or "
                "question ID for a generated form item."
            )

        mappings.append({
            "google_item_id": google_item_id,
            "google_question_id": google_question_id,
            "item_type": metadata["item_type"],
            "clarification_question_id": (
                metadata.get("clarification_question_id")
            ),
            "feature_name": metadata.get(
                "feature_name"
            ),
            "question_title": metadata["question_title"]
        })

    return mappings


# ==========================================
# RETRIEVE QUESTIONS FROM EXISTING FORM
# ==========================================

def retrieve_existing_form_questions(
    encrypted_refresh_token,
    form_id
):

    if not form_id:
        raise ValueError(
            "Google Form ID is required."
        )

    forms_service = get_google_forms_service(
        encrypted_refresh_token
    )

    try:

        form = forms_service.forms().get(
            formId=form_id
        ).execute()

        google_items = form.get(
            "items", []
        ) or []

        mappings = []

        for item in google_items:

            question_item = item.get(
                "questionItem", {}
            )

            question = question_item.get(
                "question", {}
            )

            google_item_id = item.get(
                "itemId"
            )

            google_question_id = question.get(
                "questionId"
            )

            question_title = item.get(
                "title", ""
            )

            if not google_item_id or not google_question_id:
                continue

            mappings.append({
                "google_item_id": google_item_id,
                "google_question_id": google_question_id,
                "question_title": question_title
            })

        return mappings

    except HttpError as error:

        raise RuntimeError(
            "Unable to retrieve questions from the existing "
            f"Google Form. Google API error: {error}"
        ) from error


# ==========================================
# CREATE CLIENT CLARIFICATION GOOGLE FORM
# ==========================================

def create_client_clarification_form(
    encrypted_refresh_token,
    project_name,
    project_overview,
    clarification_questions,
    developer_suggestions
):

    if not project_name:
        raise ValueError(
            "Project name is required."
        )

    # --------------------------------------
    # STEP 1: PREPARE FORM CONTENT
    # --------------------------------------

    form_title = (
        f"Project Clarification - {project_name}"
    )

    description = (
        "Please review the following questions "
        "and provide your answers so we can "
        "finalize your project requirements."
    )

    if project_overview:
        description += (
            "\n\nProject overview:\n"
            + str(project_overview)
        )

    clarification_items, clarification_mappings = (
        build_clarification_questions(
            clarification_questions
        )
    )

    suggestion_items, suggestion_mappings = (
        build_developer_suggestion_questions(
            developer_suggestions
        )
    )

    form_items = (
        clarification_items + suggestion_items
    )

    item_metadata = (
        clarification_mappings + suggestion_mappings
    )

    if not form_items:
        raise ValueError(
            "There are no clarification questions "
            "or developer suggestions to add."
        )

    # --------------------------------------
    # STEP 2: INITIALIZE GOOGLE FORMS API
    # --------------------------------------

    forms_service = get_google_forms_service(
        encrypted_refresh_token
    )

    # --------------------------------------
    # STEP 3: CREATE GOOGLE FORM
    # --------------------------------------

    created_form = forms_service.forms().create(
        body={
            "info": {
                "title": form_title
            }
        }
    ).execute()

    form_id = created_form.get(
        "formId"
    )

    if not form_id:
        raise RuntimeError(
            "Google did not return a Form ID."
        )

    # --------------------------------------
    # STEP 4: ADD FORM CONTENT
    # --------------------------------------

    requests = [
        {
            "updateFormInfo": {
                "info": {
                    "title": form_title,
                    "description": description
                },
                "updateMask": "title,description"
            }
        }
    ]

    for index, item in enumerate(form_items):

        requests.append({
            "createItem": {
                "item": item,
                "location": {
                    "index": index
                }
            }
        })

    forms_service.forms().batchUpdate(
        formId=form_id,
        body={
            "requests": requests,
            "includeFormInResponse": True
        }
    ).execute()

    # --------------------------------------
    # STEP 5: PUBLISH THE FORM
    # --------------------------------------

    forms_service.forms().setPublishSettings(
        formId=form_id,
        body={
            "publishSettings": {
                "publishState": {
                    "isPublished": True,
                    "isAcceptingResponses": True
                }
            }
        }
    ).execute()

    # --------------------------------------
    # STEP 6: ENABLE PUBLIC ACCESS
    # --------------------------------------

    enable_public_responder_access(
        encrypted_refresh_token,
        form_id
    )

    # --------------------------------------
    # STEP 7: RETRIEVE FORM DETAILS
    # --------------------------------------

    final_form = forms_service.forms().get(
        formId=form_id
    ).execute()

    responder_url = final_form.get(
        "responderUri"
    )

    edit_url = (
        f"https://docs.google.com/forms/d/"
        f"{form_id}/edit"
    )

    if not responder_url:
        raise RuntimeError(
            "Google Form was created, but its "
            "responder URL could not be retrieved."
        )

    # --------------------------------------
    # STEP 8: EXTRACT QUESTION MAPPINGS
    # --------------------------------------

    question_mappings = build_question_mappings(
        final_form,
        item_metadata
    )

    # --------------------------------------
    # STEP 9: RETURN FORM DETAILS
    # --------------------------------------

    return {
        "form_id": form_id,
        "title": form_title,
        "responder_url": responder_url,
        "edit_url": edit_url,
        "question_count": len(form_items),
        "question_mappings": question_mappings,
        "public_access_enabled": True
    }
# ==========================================
# RETRIEVE GOOGLE FORM RESPONSES
# ==========================================

def retrieve_google_form_responses(
    encrypted_refresh_token,
    form_id
):

    if not form_id:
        raise ValueError(
            "Google Form ID is required."
        )

    forms_service = get_google_forms_service(
        encrypted_refresh_token
    )

    responses = []
    page_token = None

    try:

        while True:

            request_args = {
                "formId": form_id,
                "pageSize": 500
            }

            if page_token:
                request_args["pageToken"] = page_token

            result = forms_service.forms().responses().list(
                **request_args
            ).execute()

            responses.extend(
                result.get("responses", [])
            )

            page_token = result.get("nextPageToken")

            if not page_token:
                break

        return responses

    except HttpError as error:

        raise RuntimeError(
            "Unable to retrieve Google Form responses. "
            f"Google API error: {error}"
        ) from error