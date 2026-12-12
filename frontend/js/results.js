// ==========================================
// BRIEFREADY - RESULTS PAGE
// ==========================================

const projectData = sessionStorage.getItem("briefreadyCurrentProject");
const token = localStorage.getItem("briefreadyToken");


// ==========================================
// DOM ELEMENTS
// ==========================================

const projectName = document.getElementById("resultProjectName");
const projectDescription = document.getElementById("resultProjectDescription");
const projectOverview = document.getElementById("projectOverview");

const confirmedList = document.getElementById("confirmedList");
const unclearList = document.getElementById("unclearList");
const missingList = document.getElementById("missingList");

const vagueTermsList = document.getElementById("vagueTermsList");
const deliverablesList = document.getElementById("deliverablesList");
const questionsList = document.getElementById("questionsList");

const developerSuggestionsList = document.getElementById(
    "developerSuggestionsList"
);


// ==========================================
// DISPLAY REQUIREMENTS
// ==========================================

function displayRequirements(requirements) {

    confirmedList.innerHTML = "";
    unclearList.innerHTML = "";
    missingList.innerHTML = "";

    const containers = {
        CONFIRMED: confirmedList,
        UNCLEAR: unclearList,
        MISSING: missingList
    };

    requirements.forEach(requirement => {

        const container = containers[requirement.status];

        if (!container) return;

        const item = document.createElement("div");
        item.className = "requirement-item";

        const heading = document.createElement("h3");
        heading.textContent =
            requirement.requirement_name || "Untitled requirement";

        const description = document.createElement("p");
        description.textContent = requirement.description || "";

        const priority = document.createElement("p");
        priority.textContent =
            "Priority: " + (requirement.priority || "Not specified");

        item.appendChild(heading);
        item.appendChild(description);
        item.appendChild(priority);

        if (requirement.evidence) {

            const evidence = document.createElement("p");
            evidence.textContent = "Evidence: " + requirement.evidence;

            item.appendChild(evidence);
        }

        if (requirement.classification_reason) {

            const reason = document.createElement("p");
            reason.textContent =
                "Reason: " + requirement.classification_reason;

            item.appendChild(reason);
        }

        container.appendChild(item);
    });

    showEmptyMessage(confirmedList, "No confirmed requirements found.");
    showEmptyMessage(unclearList, "No unclear requirements found.");
    showEmptyMessage(missingList, "No missing requirements found.");
}


// ==========================================
// DISPLAY VAGUE TERMS
// ==========================================

function displayVagueTerms(vagueTerms) {

    vagueTermsList.innerHTML = "";

    if (!vagueTerms || vagueTerms.length === 0) {

        vagueTermsList.textContent =
            "No saved vague-term analysis is available.";

        return;
    }

    vagueTerms.forEach(term => {

        const item = document.createElement("div");
        item.className = "vague-term-item";

        const heading = document.createElement("h3");
        heading.textContent = term.term || "";

        const context = document.createElement("p");
        context.textContent = "Context: " + (term.context || "");

        const explanation = document.createElement("p");
        explanation.textContent = term.explanation || "";

        item.appendChild(heading);
        item.appendChild(context);
        item.appendChild(explanation);

        vagueTermsList.appendChild(item);
    });
}


// ==========================================
// DISPLAY DELIVERABLES
// ==========================================

function displayDeliverables(deliverables) {

    deliverablesList.innerHTML = "";

    if (!deliverables || deliverables.length === 0) {

        deliverablesList.textContent = "No deliverables found.";

        return;
    }

    deliverables.forEach(deliverable => {

        const item = document.createElement("div");
        item.className = "deliverable-item";

        const heading = document.createElement("h3");
        heading.textContent =
            deliverable.title || "Untitled deliverable";

        const description = document.createElement("p");
        description.textContent = deliverable.description || "";

        const status = document.createElement("p");
        status.textContent =
            "Status: " +
            (deliverable.confirmation_status || "TO_BE_CONFIRMED");

        item.appendChild(heading);
        item.appendChild(description);
        item.appendChild(status);

        deliverablesList.appendChild(item);
    });
}


// ==========================================
// DISPLAY CLARIFICATION QUESTIONS
// ==========================================

function displayQuestions(questions) {

    questionsList.innerHTML = "";

    if (!questions || questions.length === 0) {

        questionsList.textContent = "No clarification questions found.";

        return;
    }

    questions.forEach(question => {

        const item = document.createElement("div");
        item.className = "question-item";

        const heading = document.createElement("h3");
        heading.textContent = question.question_text || "";

        const purpose = document.createElement("p");
        purpose.textContent = "Purpose: " + (question.purpose || "");

        const priority = document.createElement("p");
        priority.textContent =
            "Priority: " + (question.priority || "Not specified");

        item.appendChild(heading);
        item.appendChild(purpose);
        item.appendChild(priority);

        questionsList.appendChild(item);
    });
}


// ==========================================
// DISPLAY DEVELOPER-SUGGESTED FEATURES
// ==========================================

function displayDeveloperSuggestions(suggestions) {

    developerSuggestionsList.innerHTML = "";

    if (!suggestions || suggestions.length === 0) {

        developerSuggestionsList.textContent =
            "No additional developer suggestions are available for this project.";

        return;
    }

    suggestions.forEach(suggestion => {

        const item = document.createElement("div");
        item.className = "developer-suggestion-item";

        const heading = document.createElement("h3");
        heading.textContent =
            suggestion.feature_name || "Untitled feature suggestion";

        const descriptionLabel = document.createElement("strong");
        descriptionLabel.textContent = "Description";

        const description = document.createElement("p");
        description.textContent = suggestion.description || "";

        const benefitLabel = document.createElement("strong");
        benefitLabel.textContent = "Benefit";

        const benefit = document.createElement("p");
        benefit.textContent = suggestion.benefit || "";

        const questionLabel = document.createElement("strong");
        questionLabel.textContent = "Client Question";

        const question = document.createElement("p");
        question.textContent = suggestion.client_question || "";

        item.appendChild(heading);
        item.appendChild(descriptionLabel);
        item.appendChild(description);
        item.appendChild(benefitLabel);
        item.appendChild(benefit);
        item.appendChild(questionLabel);
        item.appendChild(question);

        developerSuggestionsList.appendChild(item);
    });
}


// ==========================================
// EMPTY STATE MESSAGE
// ==========================================

function showEmptyMessage(container, message) {

    if (container.children.length === 0) {

        const emptyMessage = document.createElement("p");
        emptyMessage.textContent = message;

        container.appendChild(emptyMessage);
    }
}


// ==========================================
// LOAD SAVED PROJECT ANALYSIS
// ==========================================

async function loadProjectAnalysis() {

    if (!projectData) {

        projectName.textContent = "No project found";
        projectDescription.textContent = "Please create a project first.";

        projectOverview.textContent = "No analysis available.";

        return;
    }

    if (!token) {

        alert("Your session has expired. Please log in again.");

        window.location.href = "login.html";

        return;
    }

    const project = JSON.parse(projectData);

    projectName.textContent = project.projectName;
    projectDescription.textContent = project.projectDescription;

    projectOverview.textContent = "Loading saved analysis...";

    try {

        const response = await fetch(
            `${API_BASE_URL}/projects/${project.projectId}/analysis`,
            {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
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
                data.message || "Unable to retrieve saved analysis."
            );
        }

        const analysis = data.analysis;

        sessionStorage.setItem(
            "briefreadyAnalysis",
            JSON.stringify(analysis)
        );

        projectOverview.textContent =
            analysis.project_overview || "No project overview available.";

        displayRequirements(analysis.requirements || []);

        displayVagueTerms(analysis.vague_terms || []);

        displayDeliverables(analysis.deliverables || []);

        displayQuestions(analysis.clarification_questions || []);

        displayDeveloperSuggestions(
            analysis.developer_suggestions || []
        );

    } catch (error) {

        console.error("Results loading error:", error);

        projectOverview.textContent =
            "Unable to load project analysis.";

        alert(
            error.message ||
            "Something went wrong while loading the results."
        );
    }
}


// ==========================================
// EXPAND AND COLLAPSE REQUIREMENT CARDS
// ==========================================

document.querySelectorAll(".analysis-card").forEach(card => {

    card.addEventListener("click", function (event) {

        if (event.target.closest(".requirement-item")) {
            return;
        }

        this.classList.toggle("expanded");

    });

});


// ==========================================
// VIEW PROJECT BRIEF
// ==========================================

document.getElementById("briefButton").addEventListener("click", function () {

    window.location.href = "brief.html";

});


// ==========================================
// START RESULTS PAGE
// ==========================================

loadProjectAnalysis();