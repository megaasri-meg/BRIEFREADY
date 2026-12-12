from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator


# ==========================================
# REQUIREMENT CLASSIFICATION
# ==========================================

class Requirement(BaseModel):

    requirement_name: str = Field(
        description="Short name of the requirement."
    )

    category: str = Field(
        description="Category of the requirement, such as Functional, Non-Functional, Design, or Technical."
    )

    description: str = Field(
        description="Detailed explanation of the requirement."
    )

    status: Literal["CONFIRMED", "UNCLEAR", "MISSING"]

    priority: Literal["HIGH", "MEDIUM", "LOW"]

    evidence: Optional[str] = Field(
        default=None,
        description="Exact supporting text from the original request for confirmed requirements."
    )

    classification_reason: str = Field(
        description="Reason why the requirement received this classification."
    )

    @model_validator(mode="after")
    def validate_confirmed_evidence(self):

        if self.status == "CONFIRMED" and not self.evidence:
            raise ValueError(
                "Confirmed requirements must contain supporting evidence."
            )

        return self


# ==========================================
# VAGUE TERMS
# ==========================================

class VagueTerm(BaseModel):

    term: str
    context: str
    explanation: str


# ==========================================
# PROJECT DELIVERABLES
# ==========================================

class Deliverable(BaseModel):

    title: str
    description: str

    confirmation_status: Literal[
        "CONFIRMED",
        "TO_BE_CONFIRMED"
    ]


# ==========================================
# CLARIFICATION QUESTIONS
# ==========================================

class ClarificationQuestion(BaseModel):

    question_text: str
    purpose: str

    priority: Literal["HIGH", "MEDIUM", "LOW"]


# ==========================================
# DEVELOPER-SUGGESTED FEATURES
# ==========================================

class DeveloperSuggestion(BaseModel):

    feature_name: str = Field(
        description="Name of an optional feature suggested by the developer."
    )

    description: str = Field(
        description="Explanation of how the suggested feature would work."
    )

    benefit: str = Field(
        description="Practical benefit this feature could provide to the project."
    )

    client_question: str = Field(
        description="Question asking the client whether they want this optional feature."
    )


# ==========================================
# COMPLETE AI ANALYSIS
# ==========================================

class ProjectAnalysis(BaseModel):

    project_overview: str

    requirements: list[Requirement]

    vague_terms: list[VagueTerm]

    deliverables: list[Deliverable]

    clarification_questions: list[ClarificationQuestion]

    developer_suggestions: list[DeveloperSuggestion] = Field(
        default_factory=list,
        description="Three to five relevant optional feature suggestions from the developer's perspective. These must not be treated as confirmed requirements."
    )