// ==========================================
// BRIEFREADY - EDITABLE PROJECT BRIEF
// ==========================================


// ==========================================
// PROJECT INFORMATION
// ==========================================

const projectData = sessionStorage.getItem("briefreadyCurrentProject");
const token = localStorage.getItem("briefreadyToken");


// ==========================================
// DOM ELEMENTS
// ==========================================

const projectName = document.getElementById("briefProjectName");
const overview = document.getElementById("briefOverview");

const confirmed = document.getElementById("briefConfirmed");
const unclear = document.getElementById("briefUnclear");
const missing = document.getElementById("briefMissing");

const vagueTerms = document.getElementById("briefVagueTerms");

const deliverables = document.getElementById("briefDeliverables");
const questions = document.getElementById("briefQuestions");

const developerSuggestions = document.getElementById(
    "briefDeveloperSuggestions"
);

const copyButton = document.getElementById("copyBriefButton");
const printButton = document.getElementById("printBriefButton");
const downloadButton = document.getElementById("downloadBriefButton");

const editButton = document.getElementById("editBriefButton");
const saveButton = document.getElementById("saveBriefButton");
const cancelButton = document.getElementById("cancelEditButton");
const saveMessage = document.getElementById("briefSaveMessage");


// ==========================================
// GOOGLE FORMS ELEMENTS
// ==========================================

const generateGoogleFormButton = document.getElementById(
    "generateGoogleFormButton"
);

const googleFormMessage = document.getElementById(
    "googleFormMessage"
);

const googleFormResult = document.getElementById(
    "googleFormResult"
);

const googleFormLink = document.getElementById(
    "googleFormLink"
);

const copyGoogleFormLinkButton = document.getElementById(
    "copyGoogleFormLink"
);

const openGoogleFormLink = document.getElementById(
    "openGoogleFormLink"
);


// ==========================================
// PROJECT DATA
// ==========================================

let briefContent = null;
let originalContent = null;
let originalAnalysis = null;

let isEditing = false;
let currentProject = null;


// ==========================================
// HELPER FUNCTIONS
// ==========================================

function cloneData(data) {
    return JSON.parse(JSON.stringify(data));
}


function showMessage(message, isError = false) {

    saveMessage.textContent = message;

    saveMessage.style.color = isError ? "#B75D5D" : "#66866A";
}


function showEmptyMessage(container, message) {

    const item = document.createElement("p");

    item.textContent = message;

    container.appendChild(item);
}


function createField(value, multiline = false) {

    const field = document.createElement(
        multiline ? "textarea" : "input"
    );

    field.className = "brief-edit-field";
    field.value = value || "";

    if (multiline) {
        field.rows = 3;
    }

    field.disabled = !isEditing;

    return field;
}


function createLabel(text) {

    const label = document.createElement("label");

    label.textContent = text;

    return label;
}


// ==========================================
// DISPLAY REQUIREMENTS
// ==========================================

function displayRequirements(requirements) {

    confirmed.innerHTML = "";
    unclear.innerHTML = "";
    missing.innerHTML = "";

    const containers = {
        CONFIRMED: confirmed,
        UNCLEAR: unclear,
        MISSING: missing
    };

    requirements.forEach((requirement, index) => {

        const container = containers[requirement.status];

        if (!container) return;

        const item = document.createElement("div");

        item.className = "brief-item";
        item.dataset.index = index;

        // Requirement name
        const heading = createField(
            requirement.requirement_name,
            false
        );

        heading.classList.add("brief-edit-heading");

        item.appendChild(createLabel("Requirement Name"));
        item.appendChild(heading);

        // Description
        const description = createField(
            requirement.description,
            true
        );

        item.appendChild(createLabel("Description"));
        item.appendChild(description);

        // Category
        const category = createField(
            requirement.category,
            false
        );

        item.appendChild(createLabel("Category"));
        item.appendChild(category);

        // Priority
        const priority = createField(
            requirement.priority,
            false
        );

        item.appendChild(createLabel("Priority"));
        item.appendChild(priority);

        // Evidence
        if (requirement.evidence || isEditing) {

            const evidence = createField(
                requirement.evidence,
                true
            );

            item.appendChild(createLabel("Evidence"));
            item.appendChild(evidence);
        }

        // Classification reason
        if (requirement.classification_reason || isEditing) {

            const reason = createField(
                requirement.classification_reason,
                true
            );

            item.appendChild(createLabel("Classification Reason"));
            item.appendChild(reason);
        }

        // Classification remains unchanged
        const status = document.createElement("p");

        status.textContent =
            "Classification: " + requirement.status;

        item.appendChild(status);

        container.appendChild(item);
    });

    if (confirmed.children.length === 0) {
        showEmptyMessage(confirmed, "No confirmed requirements found.");
    }

    if (unclear.children.length === 0) {
        showEmptyMessage(unclear, "No unclear requirements found.");
    }

    if (missing.children.length === 0) {
        showEmptyMessage(missing, "No missing requirements found.");
    }
}


// ==========================================
// DISPLAY VAGUE TERMS
// ==========================================

function displayVagueTerms(termList) {

    vagueTerms.innerHTML = "";

    if (!Array.isArray(termList) || termList.length === 0) {

        showEmptyMessage(
            vagueTerms,
            "No vague terms were detected in the original project request."
        );

        return;
    }

    termList.forEach((term, index) => {

        const item = document.createElement("div");

        item.className = "brief-item vague-term-brief-item";

        // Vague term
        const heading = document.createElement("h3");

        heading.textContent =
            `${index + 1}. ${term.term || "Unspecified term"}`;

        item.appendChild(heading);

        // Context
        if (term.context) {

            const contextLabel = createLabel("Context");

            const context = document.createElement("p");

            context.textContent = term.context;

            item.appendChild(contextLabel);
            item.appendChild(context);
        }

        // Explanation
        if (term.explanation) {

            const explanationLabel = createLabel("Explanation");

            const explanation = document.createElement("p");

            explanation.textContent = term.explanation;

            item.appendChild(explanationLabel);
            item.appendChild(explanation);
        }

        vagueTerms.appendChild(item);
    });
}


// ==========================================
// DISPLAY DELIVERABLES
// ==========================================

function displayDeliverables(deliverableList) {

    deliverables.innerHTML = "";

    if (!deliverableList || deliverableList.length === 0) {

        showEmptyMessage(deliverables, "No deliverables identified.");

        return;
    }

    deliverableList.forEach((deliverable, index) => {

        const item = document.createElement("div");

        item.className = "brief-item";
        item.dataset.index = index;

        const heading = createField(
            deliverable.title,
            false
        );

        heading.classList.add("brief-edit-heading");

        item.appendChild(createLabel("Deliverable Title"));
        item.appendChild(heading);

        const description = createField(
            deliverable.description,
            true
        );

        item.appendChild(createLabel("Description"));
        item.appendChild(description);

        const status = createField(
            deliverable.confirmation_status,
            false
        );

        item.appendChild(createLabel("Confirmation Status"));
        item.appendChild(status);

        deliverables.appendChild(item);
    });
}


// ==========================================
// DISPLAY CLARIFICATION QUESTIONS
// ==========================================

function displayQuestions(questionList) {

    questions.innerHTML = "";

    if (!questionList || questionList.length === 0) {

        showEmptyMessage(
            questions,
            "No clarification questions available."
        );

        return;
    }

    questionList.forEach((question, index) => {

        const item = document.createElement("div");

        item.className = "brief-item";
        item.dataset.index = index;

        const heading = createField(
            question.question_text,
            true
        );

        heading.classList.add("brief-edit-heading");

        item.appendChild(createLabel("Question"));
        item.appendChild(heading);

        const purpose = createField(
            question.purpose,
            true
        );

        item.appendChild(createLabel("Purpose"));
        item.appendChild(purpose);

        const priority = createField(
            question.priority,
            false
        );

        item.appendChild(createLabel("Priority"));
        item.appendChild(priority);

        questions.appendChild(item);
    });
}


// ==========================================
// DISPLAY DEVELOPER SUGGESTIONS
// ==========================================

function displayDeveloperSuggestions(suggestionList) {

    developerSuggestions.innerHTML = "";

    if (!suggestionList || suggestionList.length === 0) {

        showEmptyMessage(
            developerSuggestions,
            "No additional developer suggestions are available."
        );

        return;
    }

    suggestionList.forEach((suggestion, index) => {

        const item = document.createElement("div");

        item.className = "brief-item developer-brief-item";

        item.dataset.index = index;

        // Feature name
        const heading = createField(
            suggestion.feature_name,
            false
        );

        heading.classList.add("brief-edit-heading");

        item.appendChild(createLabel("Suggested Feature"));
        item.appendChild(heading);

        // Description
        const description = createField(
            suggestion.description,
            true
        );

        item.appendChild(createLabel("Description"));
        item.appendChild(description);

        // Benefit
        const benefit = createField(
            suggestion.benefit,
            true
        );

        item.appendChild(createLabel("Benefit"));
        item.appendChild(benefit);

        // Client question
        const clientQuestion = createField(
            suggestion.client_question,
            true
        );

        item.appendChild(createLabel("Client Question"));
        item.appendChild(clientQuestion);

        // Optional status
        const optionalNote = document.createElement("p");

        optionalNote.className = "suggestion-optional-note";

        optionalNote.textContent =
            "Optional suggestion — not a confirmed requirement.";

        item.appendChild(optionalNote);

        developerSuggestions.appendChild(item);
    });
}


// ==========================================
// RENDER COMPLETE PROJECT BRIEF
// ==========================================

function renderBrief() {

    overview.value = briefContent.project_overview || "";

    overview.disabled = !isEditing;

    displayRequirements(briefContent.requirements || []);

    // Vague terms always come from original AI analysis.
    // They are intentionally read-only.
    displayVagueTerms(
        originalAnalysis?.vague_terms || []
    );

    displayDeliverables(briefContent.deliverables || []);

    displayQuestions(
        briefContent.clarification_questions || []
    );

    displayDeveloperSuggestions(
        briefContent.developer_suggestions || []
    );
}


// ==========================================
// COLLECT EDITED REQUIREMENTS
// ==========================================

function collectRequirements() {

    const updatedRequirements = cloneData(
        briefContent.requirements || []
    );

    const allContainers = [
        confirmed,
        unclear,
        missing
    ];

    allContainers.forEach(container => {

        container.querySelectorAll(".brief-item").forEach(item => {

            const index = Number(item.dataset.index);

            const fields = item.querySelectorAll(
                ".brief-edit-field"
            );

            const requirement = updatedRequirements[index];

            if (!requirement) return;

            let fieldIndex = 0;

            requirement.requirement_name =
                fields[fieldIndex++].value.trim();

            requirement.description =
                fields[fieldIndex++].value.trim();

            requirement.category =
                fields[fieldIndex++].value.trim();

            requirement.priority =
                fields[fieldIndex++].value.trim();

            if (requirement.evidence || isEditing) {

                requirement.evidence =
                    fields[fieldIndex++].value.trim();
            }

            if (requirement.classification_reason || isEditing) {

                requirement.classification_reason =
                    fields[fieldIndex++].value.trim();
            }
        });
    });

    return updatedRequirements;
}


// ==========================================
// COLLECT EDITED DELIVERABLES
// ==========================================

function collectDeliverables() {

    return (briefContent.deliverables || []).map(
        (deliverable, index) => {

            const item = deliverables.querySelector(
                `.brief-item[data-index="${index}"]`
            );

            if (!item) return deliverable;

            const fields = item.querySelectorAll(".brief-edit-field");

            return {
                ...deliverable,
                title: fields[0].value.trim(),
                description: fields[1].value.trim(),
                confirmation_status: fields[2].value.trim()
            };
        }
    );
}


// ==========================================
// COLLECT EDITED QUESTIONS
// ==========================================

function collectQuestions() {

    return (briefContent.clarification_questions || []).map(
        (question, index) => {

            const item = questions.querySelector(
                `.brief-item[data-index="${index}"]`
            );

            if (!item) return question;

            const fields = item.querySelectorAll(".brief-edit-field");

            return {
                ...question,
                question_text: fields[0].value.trim(),
                purpose: fields[1].value.trim(),
                priority: fields[2].value.trim()
            };
        }
    );
}


// ==========================================
// COLLECT EDITED DEVELOPER SUGGESTIONS
// ==========================================

function collectDeveloperSuggestions() {

    return (briefContent.developer_suggestions || []).map(
        (suggestion, index) => {

            const item = developerSuggestions.querySelector(
                `.developer-brief-item[data-index="${index}"]`
            );

            if (!item) return suggestion;

            const fields = item.querySelectorAll(".brief-edit-field");

            return {
                ...suggestion,
                feature_name: fields[0].value.trim(),
                description: fields[1].value.trim(),
                benefit: fields[2].value.trim(),
                client_question: fields[3].value.trim()
            };
        }
    );
}


// ==========================================
// COLLECT ALL EDITED CONTENT
// ==========================================

function collectBriefChanges() {

    return {
        project_overview: overview.value.trim(),

        requirements: collectRequirements(),

        deliverables: collectDeliverables(),

        clarification_questions: collectQuestions(),

        developer_suggestions: collectDeveloperSuggestions()
    };
}


// ==========================================
// ENABLE EDIT MODE
// ==========================================

function enableEditMode() {

    if (!briefContent) return;

    isEditing = true;

    renderBrief();

    loadClientResponses(currentProject.projectId);

    editButton.hidden = true;
    saveButton.hidden = false;
    cancelButton.hidden = false;

    showMessage("Editing mode enabled.");
}


// ==========================================
// CANCEL EDITING
// ==========================================

function cancelEditing() {

    if (!originalContent) return;

    briefContent = cloneData(originalContent);

    isEditing = false;

    renderBrief();

    // Reload client responses after cancelling edits.
    loadClientResponses(currentProject.projectId);

    editButton.hidden = false;
    saveButton.hidden = true;
    cancelButton.hidden = true;

    showMessage("Your unsaved changes have been discarded.");
}


// ==========================================
// SAVE EDITED BRIEF TO SUPABASE
// ==========================================

async function saveBrief() {

    if (!currentProject || !token) {

        alert("Please log in and select a project first.");

        return;
    }

    try {

        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        const updatedContent = collectBriefChanges();

        const response = await fetch(
            `${API_BASE_URL}/projects/${currentProject.projectId}/brief`,
            {
                method: "PUT",

                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },

                body: JSON.stringify({
                    brief_content: updatedContent
                })
            }
        );

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            alert("Your session has expired. Please log in again.");

            window.location.href = "login.html";

            return;
        }

        if (!response.ok) {

            throw new Error(
                data.message || "Unable to save project brief."
            );
        }

        briefContent = cloneData(updatedContent);

        originalContent = cloneData(updatedContent);

        sessionStorage.setItem(
            "briefreadySavedContent",
            JSON.stringify(updatedContent)
        );

        isEditing = false;

        renderBrief();

        editButton.hidden = false;
        saveButton.hidden = true;
        cancelButton.hidden = true;

        showMessage(
            "Project brief saved successfully! Version " +
            data.brief.version_number
        );

    } catch (error) {

        console.error("Save brief error:", error);

        showMessage(
            error.message || "Unable to save changes.",
            true
        );

    } finally {

        saveButton.disabled = false;
        saveButton.textContent = "Save Changes";
    }
}


// ==========================================
// LOAD PROJECT BRIEF
// ==========================================

async function loadProjectBrief() {

    if (!projectData) {

        projectName.textContent = "No project found";

        overview.value = "Please create a project first.";

        return;
    }

    if (!token) {

        alert("Your session has expired. Please log in again.");

        window.location.href = "login.html";

        return;
    }

    try {

        currentProject = JSON.parse(projectData);

        if (
            !currentProject ||
            !currentProject.projectId
        ) {
            throw new Error("Invalid project information.");
        }

        projectName.textContent =
            currentProject.projectName || "Untitled Project";

        overview.value = "Loading project overview...";


        // ----------------------------------
        // FETCH ORIGINAL AI ANALYSIS
        // ----------------------------------

        const analysisResponse = await fetch(
            `${API_BASE_URL}/projects/${currentProject.projectId}/analysis`,
            {
                method: "GET",

                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const analysisData = await analysisResponse.json();

        if (analysisResponse.status === 401) {

            throw new Error("Your session has expired. Please log in again.");
        }

        if (!analysisResponse.ok) {

            throw new Error(
                analysisData.message || "Unable to retrieve project analysis."
            );
        }

        originalAnalysis = analysisData.analysis || {};


        // ----------------------------------
        // FETCH PREVIOUSLY SAVED BRIEF
        // ----------------------------------

        const savedResponse = await fetch(
            `${API_BASE_URL}/projects/${currentProject.projectId}/brief`,
            {
                method: "GET",

                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const savedData = await savedResponse.json();

        if (savedResponse.status === 401) {

            throw new Error("Your session has expired. Please log in again.");
        }

        if (!savedResponse.ok) {

            throw new Error(
                savedData.message || "Unable to retrieve saved brief."
            );
        }


        // ----------------------------------
        // USE SAVED CONTENT WHEN AVAILABLE
        // ----------------------------------

        if (savedData.brief) {

            briefContent = cloneData(
                savedData.brief.brief_content || {}
            );

            // Preserve AI suggestions for older saved briefs.
            if (!Array.isArray(briefContent.developer_suggestions)) {

                briefContent.developer_suggestions =
                    originalAnalysis.developer_suggestions || [];
            }

        } else {

            // Build brief from original AI analysis.
            briefContent = {

                project_overview:
                    originalAnalysis.project_overview || "",

                requirements:
                    originalAnalysis.requirements || [],

                deliverables:
                    originalAnalysis.deliverables || [],

                clarification_questions:
                    originalAnalysis.clarification_questions || [],

                developer_suggestions:
                    originalAnalysis.developer_suggestions || []
            };
        }


        // Ensure older saved briefs have all expected fields.
        briefContent.requirements =
            Array.isArray(briefContent.requirements)
                ? briefContent.requirements
                : [];

        briefContent.deliverables =
            Array.isArray(briefContent.deliverables)
                ? briefContent.deliverables
                : [];

        briefContent.clarification_questions =
            Array.isArray(briefContent.clarification_questions)
                ? briefContent.clarification_questions
                : [];

        briefContent.developer_suggestions =
            Array.isArray(briefContent.developer_suggestions)
                ? briefContent.developer_suggestions
                : [];


        originalContent = cloneData(briefContent);

        sessionStorage.setItem(
            "briefreadyAnalysis",
            JSON.stringify(originalAnalysis)
        );

        sessionStorage.setItem(
            "briefreadySavedContent",
            JSON.stringify(briefContent)
        );

        isEditing = false;

        renderBrief();

        // LOAD CLIENT RESPONSES AUTOMATICALLY
        await loadClientResponses(currentProject.projectId);

        editButton.hidden = false;
        saveButton.hidden = true;
        cancelButton.hidden = true;

    } catch (error) {

        console.error("Project brief loading error:", error);

        overview.value = "Unable to load project information.";

        alert(error.message || "Unable to load the project brief.");

        if (error.message.includes("session has expired")) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            window.location.href = "login.html";
        }
    }
}


// ==========================================
// BUILD TEXT VERSION OF PROJECT BRIEF
// ==========================================

function buildBriefText() {

    const lines = [];

    lines.push("BRIEFREADY");
    lines.push("PROJECT DOCUMENT");
    lines.push("PROJECT BRIEF");
    lines.push("==========================================");
    lines.push("");

    lines.push("PROJECT NAME");
    lines.push(currentProject.projectName || "Untitled Project");
    lines.push("");

    lines.push("PROJECT OVERVIEW");
    lines.push(briefContent.project_overview || "Not provided.");
    lines.push("");

    // Original project request
    lines.push("ORIGINAL PROJECT REQUEST");

    lines.push(
        currentProject.projectDescription || "Not provided."
    );

    lines.push("");
    lines.push("==========================================");


    // ----------------------------------
    // REQUIREMENTS
    // ----------------------------------

    const statuses = [
        {
            status: "CONFIRMED",
            title: "CONFIRMED REQUIREMENTS"
        },
        {
            status: "UNCLEAR",
            title: "UNCLEAR REQUIREMENTS"
        },
        {
            status: "MISSING",
            title: "MISSING REQUIREMENTS"
        }
    ];

    statuses.forEach(group => {

        lines.push("");
        lines.push(group.title);
        lines.push("------------------------------------------");

        const requirements = (
            briefContent.requirements || []
        ).filter(
            requirement => requirement.status === group.status
        );

        if (requirements.length === 0) {

            lines.push("No requirements found.");
        }

        requirements.forEach((requirement, index) => {

            lines.push("");

            lines.push(
                `${index + 1}. ${requirement.requirement_name || "Untitled Requirement"}`
            );

            lines.push(
                "Description: " +
                (requirement.description || "Not provided.")
            );

            lines.push(
                "Category: " +
                (requirement.category || "Not specified")
            );

            lines.push(
                "Priority: " +
                (requirement.priority || "Not specified")
            );

            if (requirement.evidence) {

                lines.push(
                    "Evidence: " + requirement.evidence
                );
            }

            if (requirement.classification_reason) {

                lines.push(
                    "Classification Reason: " +
                    requirement.classification_reason
                );
            }

            lines.push(
                "Classification: " + requirement.status
            );
        });
    });


    // ----------------------------------
    // VAGUE TERMS DETECTED
    // ----------------------------------

    lines.push("");
    lines.push("==========================================");
    lines.push("VAGUE TERMS DETECTED");
    lines.push("------------------------------------------");

    lines.push(
        "The following words or expressions need clearer definitions or measurable expectations."
    );

    const vagueTermList = originalAnalysis?.vague_terms || [];

    if (vagueTermList.length === 0) {

        lines.push("No vague terms detected.");

    }

    vagueTermList.forEach((term, index) => {

        lines.push("");

        lines.push(
            `${index + 1}. ${term.term || "Unspecified term"}`
        );

        lines.push(
            "Context: " + (term.context || "Not provided.")
        );

        lines.push(
            "Explanation: " + (term.explanation || "Not provided.")
        );
    });


    // ----------------------------------
    // DELIVERABLES
    // ----------------------------------

    lines.push("");
    lines.push("==========================================");
    lines.push("DELIVERABLES CHECKLIST");
    lines.push("------------------------------------------");

    const deliverableList = briefContent.deliverables || [];

    if (deliverableList.length === 0) {

        lines.push("No deliverables identified.");
    }

    deliverableList.forEach((deliverable, index) => {

        lines.push("");

        lines.push(
            `${index + 1}. ${deliverable.title || "Untitled Deliverable"}`
        );

        lines.push(
            "Description: " +
            (deliverable.description || "Not provided.")
        );

        lines.push(
            "Confirmation Status: " +
            (deliverable.confirmation_status || "Not specified")
        );
    });


    // ----------------------------------
    // CLARIFICATION QUESTIONS
    // ----------------------------------

    lines.push("");
    lines.push("==========================================");
    lines.push("PENDING CLARIFICATIONS");
    lines.push("------------------------------------------");

    const questionList =
        briefContent.clarification_questions || [];

    if (questionList.length === 0) {

        lines.push("No clarification questions available.");
    }

    questionList.forEach((question, index) => {

        lines.push("");

        lines.push(
            `${index + 1}. ${question.question_text || "Untitled Question"}`
        );

        lines.push(
            "Purpose: " +
            (question.purpose || "Not provided.")
        );

        lines.push(
            "Priority: " +
            (question.priority || "Not specified")
        );
    });


    // ----------------------------------
    // DEVELOPER-SUGGESTED FEATURES
    // ----------------------------------

    lines.push("");
    lines.push("==========================================");
    lines.push("OPTIONAL DEVELOPER SUGGESTIONS");
    lines.push("------------------------------------------");

    lines.push(
        "The following ideas are optional recommendations. " +
        "They are not confirmed project requirements or mandatory deliverables."
    );

    const suggestionList =
        briefContent.developer_suggestions || [];

    if (suggestionList.length === 0) {

        lines.push("No additional developer suggestions available.");
    }

    suggestionList.forEach((suggestion, index) => {

        lines.push("");

        lines.push(
            `${index + 1}. ${suggestion.feature_name || "Untitled Suggestion"}`
        );

        lines.push(
            "Description: " +
            (suggestion.description || "Not provided.")
        );

        lines.push(
            "Benefit: " +
            (suggestion.benefit || "Not provided.")
        );

        lines.push(
            "Client Question: " +
            (suggestion.client_question || "Not provided.")
        );

        lines.push(
            "Status: Optional suggestion — not a confirmed requirement."
        );
    });


    lines.push("");
    lines.push("==========================================");
    lines.push("Generated using BRIEFREADY.");

    return lines.join("\n");
}


// ==========================================
// GENERATE CLIENT CLARIFICATION GOOGLE FORM
// ==========================================

async function generateGoogleForm() {

    if (!currentProject || !currentProject.projectId || !token) {

        googleFormMessage.textContent =
            "Please log in and select a project first.";

        return;
    }

    if (isEditing) {

        googleFormMessage.textContent =
            "Please save or cancel your changes before generating the form.";

        return;
    }

    try {

        generateGoogleFormButton.disabled = true;

        generateGoogleFormButton.textContent =
            "Generating Google Form...";

        googleFormMessage.textContent =
            "Creating your client's clarification form. Please wait.";

        googleFormResult.hidden = true;

        const response = await fetch(
            `${API_BASE_URL}/questionnaires/projects/${currentProject.projectId}/google-form`,
            {
                method: "POST",

                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const responseData = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            alert("Your session has expired. Please log in again.");

            window.location.href = "login.html";

            return;
        }

        if (!response.ok) {

            throw new Error(
                responseData.message ||
                "Unable to generate the Google Form."
            );
        }

        // Backend returns form details inside questionnaire.
        const questionnaire = responseData.questionnaire;

        if (!questionnaire || !questionnaire.responder_url) {

            throw new Error(
                "Google Form was created, but its sharing link is missing."
            );
        }

        // Display the client-facing responder link.
        googleFormLink.value = questionnaire.responder_url;

        openGoogleFormLink.href = questionnaire.responder_url;

        googleFormResult.hidden = false;

        googleFormMessage.textContent =
            "Your client clarification form was created successfully!";

    } catch (error) {

        console.error("Google Form generation error:", error);

        googleFormMessage.textContent =
            error.message || "Unable to generate the Google Form.";

    } finally {

        generateGoogleFormButton.disabled = false;

        generateGoogleFormButton.textContent =
            "Generate Client Clarification Form";
    }
}


// ==========================================
// COPY GOOGLE FORM LINK
// ==========================================

copyGoogleFormLinkButton.addEventListener("click", async function () {

    try {

        await navigator.clipboard.writeText(
            googleFormLink.value
        );

        googleFormMessage.textContent =
            "Google Form link copied successfully!";

    } catch (error) {

        console.error("Google Form copy error:", error);

        googleFormMessage.textContent =
            "Unable to copy the link. Please copy it manually.";
    }
});


// ==========================================
// COPY PROJECT BRIEF
// ==========================================

copyButton.addEventListener("click", async function () {

    try {

        if (isEditing) {

            alert("Please save or cancel your changes before copying.");

            return;
        }

        const briefText = buildBriefText();

        await navigator.clipboard.writeText(briefText);

        alert("Project brief copied successfully!");

    } catch (error) {

        console.error("Copy error:", error);

        alert("Unable to copy the project brief. Please try again.");
    }
});


// ==========================================
// PRINT / SAVE AS PDF
// ==========================================

printButton.addEventListener("click", function () {

    if (isEditing) {

        alert("Please save or cancel your changes before printing.");

        return;
    }

    window.print();
});


// ==========================================
// DOWNLOAD PROJECT BRIEF PDF
// ==========================================

downloadButton.addEventListener("click", async function () {

    if (!projectData || !token || !currentProject) {

        alert("Please log in and select a project first.");

        return;
    }

    if (isEditing) {

        alert("Please save or cancel your changes before downloading.");

        return;
    }

    try {

        downloadButton.disabled = true;

        downloadButton.textContent = "Generating PDF...";

        const response = await fetch(
            `${API_BASE_URL}/projects/${currentProject.projectId}/brief/pdf`,
            {
                method: "GET",

                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            alert("Your session has expired. Please log in again.");

            window.location.href = "login.html";

            return;
        }

        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                errorData.message || "Unable to generate PDF."
            );
        }

        const pdfBlob = await response.blob();

        const pdfURL = URL.createObjectURL(pdfBlob);

        const link = document.createElement("a");

        const safeName = (
            currentProject.projectName || "Project_Brief"
        ).replace(/[^a-z0-9_-]/gi, "_");

        link.href = pdfURL;

        link.download = `${safeName}.pdf`;

        document.body.appendChild(link);

        link.click();

        link.remove();

        // Give the browser time to start the download.
        setTimeout(() => {
            URL.revokeObjectURL(pdfURL);
        }, 1000);

        alert("Project brief PDF downloaded successfully!");

    } catch (error) {

        console.error("PDF download error:", error);

        alert(error.message || "Unable to download the PDF.");

    } finally {

        downloadButton.disabled = false;

        downloadButton.textContent = "Download Brief";
    }
});


// ==========================================
// BUTTON EVENTS
// ==========================================

editButton.addEventListener("click", enableEditMode);

generateGoogleFormButton.addEventListener(
    "click",
    generateGoogleForm
);

saveButton.addEventListener("click", saveBrief);

cancelButton.addEventListener("click", cancelEditing);


// ==========================================
// START PROJECT BRIEF
// ==========================================

loadProjectBrief();


// ==========================================
// LOAD CLIENT RESPONSES
// ==========================================

async function loadClientResponses(projectId) {

    const responsesContainer = document.getElementById("clientResponses");

    if (!responsesContainer || !projectId) {
        return;
    }

    const token = localStorage.getItem("briefreadyToken");

    try {

        responsesContainer.innerHTML = `
            <p class="client-responses-empty">
                Loading client responses...
            </p>
        `;

        const response = await fetch(
            `${API_BASE_URL}/questionnaires/projects/${encodeURIComponent(projectId)}/responses`,
            {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(
                data.message || "Unable to load client responses."
            );
        }

        if (!data.responses || data.responses.length === 0) {

            responsesContainer.innerHTML = `
                <p class="client-responses-empty">
                    No client responses have been received yet.
                </p>
            `;

            return;
        }

        responsesContainer.innerHTML = data.responses.map(item => {

            const question = escapeResponseHtml(
                item.question || "Unknown question"
            );

            const answer = escapeResponseHtml(
                item.answer || "No answer provided"
            );

            const responseType =
                item.item_type === "DEVELOPER_SUGGESTION"
                    ? "Developer Suggestion"
                    : "Clarification";

            const submittedDate = item.submitted_at
                ? new Date(item.submitted_at).toLocaleString()
                : "Date unavailable";

            return `
                <div class="client-response-card">

                    <div class="client-response-header">

                        <span class="client-response-type">
                            ${responseType}
                        </span>

                    </div>

                    <h3 class="client-response-question">
                        ${question}
                    </h3>

                    <div class="client-response-answer">
                        ${answer}
                    </div>

                    <span class="client-response-date">
                        Submitted: ${submittedDate}
                    </span>

                </div>
            `;

        }).join("");

    } catch (error) {

        console.error("CLIENT RESPONSES ERROR:", error);

        responsesContainer.innerHTML = `
            <p class="client-responses-empty">
                Unable to load client responses. Please try again.
            </p>
        `;
    }
}

// ==========================================
// ESCAPE HTML
// ==========================================

function escapeResponseHtml(value) {

    return String(value).replace(/[&<>"']/g, character => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[character];
    });
}

// ==========================================
// AI BRIEF UPDATE USING CLIENT RESPONSES
// ==========================================

let proposedBriefUpdate = null;


// ==========================================
// REQUEST AI BRIEF UPDATE
// ==========================================

async function requestBriefUpdate() {

    const updateButton = document.getElementById(
        "updateBriefFromResponsesButton"
    );

    const message = document.getElementById(
        "briefUpdateMessage"
    );

    const reviewSection = document.getElementById(
        "briefUpdateReview"
    );

    if (!currentProject || !token) {

        showMessage("Please log in and select a project first.", true);

        return;
    }

    try {

        updateButton.disabled = true;
        updateButton.textContent = "Analysing Client Responses...";

        message.textContent =
            "AI is analysing the client's answers and preparing a proposed brief.";

        reviewSection.hidden = true;

        const response = await fetch(
            `${API_BASE_URL}/projects/${encodeURIComponent(currentProject.projectId)}/brief/update-from-responses`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {

            throw new Error(
                data.message || "Unable to generate updated brief."
            );
        }

        proposedBriefUpdate = data.proposed_brief;

        renderBriefUpdateReview(data);

        message.textContent =
            "AI analysis completed. Please review the proposed changes.";

    } catch (error) {

        console.error("AI BRIEF UPDATE ERROR:", error);

        message.textContent =
            error.message || "Unable to generate the updated brief.";

    } finally {

        updateButton.disabled = false;

        updateButton.textContent =
            "Update Brief Using Client Responses";
    }
}


// ==========================================
// DISPLAY PROPOSED CHANGES
// ==========================================

function renderBriefUpdateReview(data) {

    const reviewSection = document.getElementById(
        "briefUpdateReview"
    );

    const summaryContainer = document.getElementById(
        "briefUpdateSummary"
    );

    const changesContainer = document.getElementById(
        "briefUpdateChanges"
    );

    const changes = data.changes || [];

    summaryContainer.innerHTML = `
        <div class="brief-update-summary">

            <h3>Update Summary</h3>

            <p>
                ${data.responses_used || 0}
                client responses analysed.
            </p>

            <p>
                ${changes.length}
                proposed changes identified.
            </p>

        </div>
    `;

    if (changes.length === 0) {

        changesContainer.innerHTML = `
            <p>No changes were identified.</p>
        `;

    } else {

        changesContainer.innerHTML = changes.map(change => {

            const item = escapeResponseHtml(
                change.item || "Unnamed item"
            );

            const reason = escapeResponseHtml(
                change.reason || ""
            );

            const answer = escapeResponseHtml(
                change.client_answer || ""
            );

            const changeType = escapeResponseHtml(
                change.change_type || "UPDATED"
            );

            const section = escapeResponseHtml(
                change.section || ""
            );

            return `
                <div class="brief-update-change">

                    <span class="client-response-type">
                        ${changeType}
                    </span>

                    <h3>${item}</h3>

                    <p>
                        <strong>Section:</strong>
                        ${section}
                    </p>

                    <p>
                        <strong>Client answer:</strong>
                        ${answer}
                    </p>

                    <p>
                        <strong>Reason:</strong>
                        ${reason}
                    </p>

                </div>
            `;

        }).join("");
    }

    reviewSection.hidden = false;

    reviewSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// ==========================================
// ACCEPT PROPOSED BRIEF UPDATE
// ==========================================

function acceptBriefUpdate() {

    if (!proposedBriefUpdate) {

        showMessage("No proposed brief update is available.", true);

        return;
    }

    if (isEditing) {

        const confirmAccept = confirm(
            "You currently have unsaved edits. Accepting the AI proposal will replace those edits. Continue?"
        );

        if (!confirmAccept) {
            return;
        }
    }

    // Preserve existing information.
    const existingVagueTerms =
        briefContent?.vague_terms || [];

    const existingSuggestions =
        briefContent?.developer_suggestions || [];

    // Copy the AI proposal.
    briefContent = cloneData(proposedBriefUpdate);

    // Preserve information not modified by the AI endpoint.
    briefContent.vague_terms =
        proposedBriefUpdate.vague_terms || existingVagueTerms;

    briefContent.developer_suggestions =
        proposedBriefUpdate.developer_suggestions ||
        existingSuggestions;

    // Remove unrelated text accidentally appended by the AI.
    briefContent.project_overview =
        (briefContent.project_overview || "")
            .replace(/\s*i am editing it\s*$/i, "")
            .trim();

    // Enter the existing editing workflow.
    isEditing = true;

    renderBrief();

    editButton.hidden = true;
    saveButton.hidden = false;
    cancelButton.hidden = false;

    document.getElementById("briefUpdateReview").hidden = true;

    proposedBriefUpdate = null;

    showMessage(
        "Proposed AI updates accepted. Review and edit the brief, then click Save Changes."
    );

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


// ==========================================
// REJECT PROPOSED BRIEF UPDATE
// ==========================================

function rejectBriefUpdate() {

    proposedBriefUpdate = null;

    document.getElementById(
        "briefUpdateReview"
    ).hidden = true;

    document.getElementById(
        "briefUpdateMessage"
    ).textContent = "Proposed updates rejected. Your saved brief remains unchanged.";

}


// ==========================================
// AI UPDATE BUTTON EVENTS
// ==========================================

document.getElementById(
    "updateBriefFromResponsesButton"
).addEventListener(
    "click",
    requestBriefUpdate
);


document.getElementById(
    "acceptBriefUpdateButton"
).addEventListener(
    "click",
    acceptBriefUpdate
);


document.getElementById(
    "rejectBriefUpdateButton"
).addEventListener(
    "click",
    rejectBriefUpdate
);