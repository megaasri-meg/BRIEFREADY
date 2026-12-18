from typing import Literal

from pydantic import BaseModel, Field, model_validator

from schemas.analysis_schema import (
    Requirement,
    Deliverable,
    ClarificationQuestion
)


class BriefChange(BaseModel):

    section: Literal[
        "REQUIREMENTS",
        "DELIVERABLES",
        "CLARIFICATION_QUESTIONS",
        "PROJECT_OVERVIEW"
    ]

    item: str

    change_type: Literal[
        "ADDED",
        "UPDATED",
        "RESOLVED",
        "UNCHANGED"
    ]

    reason: str

    client_answer: str


class BriefUpdateResult(BaseModel):

    project_overview: str

    requirements: list[Requirement]

    deliverables: list[Deliverable]

    clarification_questions: list[ClarificationQuestion]

    changes: list[BriefChange] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_update(self):

        if not self.project_overview.strip():
            raise ValueError(
                "Updated project overview cannot be empty."
            )

        return self