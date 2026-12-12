from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    KeepTogether
)


# ==========================================
# PDF CONFIGURATION
# ==========================================

PRIMARY_COLOR = colors.HexColor("#5E4749")
ACCENT_COLOR = colors.HexColor("#DBE8D8")
TEXT_COLOR = colors.HexColor("#333333")


def generate_project_brief_pdf(project, analysis):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="BRIEFREADY Project Brief",
        author="BRIEFREADY"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "BriefTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        textColor=PRIMARY_COLOR,
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "BriefSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        textColor=TEXT_COLOR,
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        textColor=PRIMARY_COLOR,
        spaceBefore=15,
        spaceAfter=7,
        keepWithNext=True
    )

    item_heading_style = ParagraphStyle(
        "ItemHeading",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=PRIMARY_COLOR,
        spaceBefore=7,
        spaceAfter=5,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "BriefBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=TEXT_COLOR,
        spaceAfter=5,
        splitLongWords=1
    )

    small_style = ParagraphStyle(
        "BriefSmall",
        parent=body_style,
        fontSize=8.5,
        leading=12
    )

    story = []

    # ==========================================
    # SAFE TEXT HANDLING
    # ==========================================

    def safe_text(value):

        if value is None:
            return "Not provided."

        text = str(value)

        # Preserve line breaks.
        text = escape(text)

        text = text.replace("\r\n", "<br/>")
        text = text.replace("\n", "<br/>")
        text = text.replace("\r", "<br/>")

        return text

    def add_paragraph(text, style=body_style):

        story.append(
            Paragraph(safe_text(text), style)
        )

        story.append(Spacer(1, 3))

    def add_section(title):

        story.append(Spacer(1, 8))

        story.append(
            Paragraph(
                safe_text(title),
                heading_style
            )
        )

        story.append(
            HRFlowable(
                width="100%",
                color=ACCENT_COLOR,
                thickness=1
            )
        )

        story.append(Spacer(1, 7))

    def add_item(title, description=None):

        elements = [
            Paragraph(
                safe_text(title),
                item_heading_style
            )
        ]

        if description:
            elements.append(
                Paragraph(
                    safe_text(description),
                    body_style
                )
            )

        story.append(KeepTogether(elements))

    # ==========================================
    # DOCUMENT HEADER
    # ==========================================

    story.append(
        Paragraph("BRIEFREADY", title_style)
    )

    story.append(
        Paragraph("PROJECT BRIEF", subtitle_style)
    )

    story.append(
        HRFlowable(
            width="100%",
            color=ACCENT_COLOR,
            thickness=1.5
        )
    )

    story.append(Spacer(1, 12))

    # ==========================================
    # PROJECT INFORMATION
    # ==========================================

    add_section("Project Information")

    add_paragraph(
        f"Project Name: {project.get('project_name', 'Untitled Project')}"
    )

    add_paragraph(
        f"Original Request: {project.get('original_request', '')}"
    )

    # ==========================================
    # PROJECT OVERVIEW
    # ==========================================

    add_section("Project Overview")

    add_paragraph(
        analysis.get(
            "project_overview",
            "No overview available."
        )
    )

    # ==========================================
    # REQUIREMENTS
    # ==========================================

    requirement_sections = [
        ("Confirmed Requirements", "CONFIRMED"),
        ("Unclear Requirements", "UNCLEAR"),
        ("Missing Requirements", "MISSING")
    ]

    requirements = analysis.get("requirements") or []

    for section_title, status in requirement_sections:

        add_section(section_title)

        matching = [
            item for item in requirements
            if item.get("status") == status
        ]

        if not matching:
            add_paragraph("No items identified.")
            continue

        for index, item in enumerate(matching, start=1):

            add_item(
                f"{index}. {item.get('requirement_name', 'Requirement')}"
            )

            add_paragraph(
                f"Description: {item.get('description', '')}"
            )

            add_paragraph(
                f"Category: {item.get('category', 'Not specified')}"
            )

            add_paragraph(
                f"Priority: {item.get('priority', 'Not specified')}"
            )

            if item.get("evidence"):

                add_paragraph(
                    f"Evidence: {item['evidence']}",
                    small_style
                )

            if item.get("classification_reason"):

                add_paragraph(
                    f"Classification Reason: {item['classification_reason']}",
                    small_style
                )

            add_paragraph(
                f"Classification: {status}"
            )

    # ==========================================
    # VAGUE TERMS
    # ==========================================

    add_section("Vague Terms Detected")

    vague_terms = analysis.get("vague_terms") or []

    if not vague_terms:

        add_paragraph("No vague terms identified.")

    for index, term in enumerate(vague_terms, start=1):

        if isinstance(term, dict):

            term_name = (
                term.get("term")
                or term.get("text")
                or "Unspecified term"
            )

            explanation = (
                term.get("explanation")
                or term.get("reason")
                or ""
            )

            add_item(
                f"{index}. {term_name}",
                explanation
            )

        else:

            add_paragraph(
                f"{index}. {term}"
            )

    # ==========================================
    # DELIVERABLES
    # ==========================================

    add_section("Deliverables Checklist")

    deliverables = analysis.get("deliverables") or []

    if not deliverables:

        add_paragraph("No deliverables identified.")

    for index, item in enumerate(deliverables, start=1):

        add_item(
            f"[ ] {index}. {item.get('title', 'Deliverable')}"
        )

        add_paragraph(
            f"Description: {item.get('description', '')}"
        )

        add_paragraph(
            "Confirmation Status: "
            + str(
                item.get(
                    "confirmation_status",
                    "TO_BE_CONFIRMED"
                )
            )
        )

    # ==========================================
    # CLARIFICATION QUESTIONS
    # ==========================================

    add_section("Pending Clarifications")

    questions = analysis.get("clarification_questions") or []

    if not questions:

        add_paragraph("No clarification questions identified.")

    for index, question in enumerate(questions, start=1):

        add_item(
            f"{index}. {question.get('question_text', '')}"
        )

        add_paragraph(
            f"Purpose: {question.get('purpose', '')}"
        )

        add_paragraph(
            f"Priority: {question.get('priority', 'Not specified')}"
        )

    # ==========================================
    # OPTIONAL DEVELOPER SUGGESTIONS
    # ==========================================

    add_section("Optional Developer Suggestions")

    add_paragraph(
        "The following suggestions are optional recommendations. "
        "They are not confirmed requirements or mandatory deliverables."
    )

    suggestions = analysis.get("developer_suggestions") or []

    if not suggestions:

        add_paragraph(
            "No additional developer suggestions available."
        )

    for index, suggestion in enumerate(suggestions, start=1):

        add_item(
            f"{index}. {suggestion.get('feature_name', 'Suggested Feature')}"
        )

        add_paragraph(
            f"Description: {suggestion.get('description', '')}"
        )

        add_paragraph(
            f"Benefit: {suggestion.get('benefit', '')}"
        )

        add_paragraph(
            f"Client Question: {suggestion.get('client_question', '')}"
        )

        add_paragraph(
            "Status: Optional suggestion — not a confirmed requirement.",
            small_style
        )

    # ==========================================
    # FOOTER / PAGE NUMBERS
    # ==========================================

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(
            colors.HexColor("#777777")
        )

        canvas.drawString(
            18 * mm,
            10 * mm,
            "Generated using BRIEFREADY"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # ==========================================
    # BUILD PDF
    # ==========================================

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()