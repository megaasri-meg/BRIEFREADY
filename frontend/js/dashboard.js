// ==========================================
// BRIEFREADY DASHBOARD
// ==========================================

console.log("BRIEFREADY DASHBOARD JS LOADED");
// ==========================================
// AUTHENTICATION CHECK
// ==========================================

const token = localStorage.getItem("briefreadyToken");
const storedUser = localStorage.getItem("briefreadyUser");

// Check authentication when the dashboard is restored
// through Chrome's Back/Forward navigation.
window.addEventListener("pageshow", function () {

    const currentToken = localStorage.getItem("briefreadyToken");
    const currentUser = localStorage.getItem("briefreadyUser");

    if (!currentToken || !currentUser) {
        window.location.replace("login.html");
    }

});

// Initial authentication check
if (!token || !storedUser) {
    window.location.replace("login.html");
}


// ==========================================
// USER INFORMATION
// ==========================================

const welcomeHeading = document.getElementById("welcomeHeading");

try {

    const user = JSON.parse(storedUser);

    const fullName =
        user.user_metadata?.full_name ||
        user.user_metadata?.fullName ||
        user.full_name ||
        user.fullName ||
        user.email ||
        "User";

    const firstName = fullName.split(" ")[0];

    welcomeHeading.textContent = `Welcome back, ${firstName}.`;

} catch (error) {

    console.error("Unable to load user information:", error);

}


// ==========================================
// LOGOUT
// ==========================================

const logoutButton = document.getElementById("logoutButton");

logoutButton.addEventListener("click", function () {

    // Clear authentication information
    localStorage.removeItem("briefreadyToken");
    localStorage.removeItem("briefreadyUser");

    // Prevent returning to the dashboard through browser history
    window.location.replace("index.html");

});


// ==========================================
// PROJECT ELEMENTS
// ==========================================

const loadingProjects = document.getElementById("loadingProjects");
const projectsList = document.getElementById("projectsList");
const emptyProjects = document.getElementById("emptyProjects");
const projectsError = document.getElementById("projectsError");
const projectsErrorMessage = document.getElementById("projectsErrorMessage");
const retryProjects = document.getElementById("retryProjects");


// ==========================================
// LOAD PROJECTS FROM BACKEND
// ==========================================

async function loadProjects() {

    loadingProjects.hidden = false;
    projectsList.hidden = true;
    emptyProjects.hidden = true;
    projectsError.hidden = true;

    try {

        const response = await fetch(`${API_BASE_URL}/projects`, {

            method: "GET",

            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            }

        });

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            window.location.href = "login.html";
            return;

        }

        if (!response.ok) {

            throw new Error(data.message || "Unable to retrieve projects.");

        }

        const projects = data.projects || [];

        projectData = projects;
        console.log("Projects loaded:", projectData);

        loadingProjects.hidden = true;

        if (projects.length === 0) {

            emptyProjects.hidden = false;
            return;

        }

        // ==========================================
        // DISPLAY CLICKABLE PROJECT CARDS
        // ==========================================

        projectsList.innerHTML = projects.map(project => {

            const projectName = escapeHTML(
                project.project_name || "Untitled Project"
            );

            const description = escapeHTML(
                project.original_request || "No project description available."
            );

            const status = escapeHTML(
                (project.analysis_status || "PENDING").replaceAll("_", " ")
            );

            const date = project.created_at
                ? new Date(project.created_at).toLocaleDateString()
                : "Date unavailable";

            const projectId = escapeHTML(project.project_id);

            return `
                <div class="project-card"
                     data-project-id="${projectId}"
                     tabindex="0"
                     role="button"
                     aria-label="Open project ${projectName}">

                    <h3>${projectName}</h3>

                    <p>${description}</p>

                    <span class="project-status">
                        ${status}
                    </span>

                    <span class="project-date">
                        Created: ${date}
                    </span>

                </div>
            `;

        }).join("");

        projectsList.hidden = false;

    } catch (error) {

        console.error("Project loading error:", error);

        loadingProjects.hidden = true;
        projectsError.hidden = false;

        projectsErrorMessage.textContent =
            error.message || "Something went wrong. Please try again.";

    }

}


// ==========================================
// OPEN PROJECT
// ==========================================

function openProject(projectCard) {

    const projectId = projectCard.dataset.projectId;

    const selectedProject = projectData.find(
        project => String(project.project_id) === String(projectId)
    );

    if (!selectedProject) {
        console.error("Selected project could not be found.");
        return;
    }

    // Save selected project information
    sessionStorage.setItem(
        "briefreadyCurrentProject",
        JSON.stringify({
            projectId: selectedProject.project_id,
            projectName: selectedProject.project_name,
            projectDescription: selectedProject.original_request
        })
    );

    console.log(
        "Selected project saved:",
        sessionStorage.getItem("briefreadyCurrentProject")
    );

    // Navigate to Results
    window.location.assign("./results.html");

}

// ==========================================
// PROJECT CARD CLICK EVENTS
// ==========================================

let projectData = [];

projectsList.addEventListener("click", function (event) {

    console.log("Dashboard click detected!");

    const projectCard = event.target.closest(".project-card");

    console.log("Selected card:", projectCard);

    if (!projectCard) return;

    openProject(projectCard);

});


// Also support Enter and Space keyboard controls
projectsList.addEventListener("keydown", function (event) {

    if (
        event.key !== "Enter" &&
        event.key !== " "
    ) {
        return;
    }

    const projectCard = event.target.closest(".project-card");

    if (!projectCard) return;

    event.preventDefault();

    openProject(projectCard);

});


// ==========================================
// ESCAPE HTML TO PREVENT HTML INJECTION
// ==========================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, function (character) {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"

        };

        return entities[character];

    });

}


// ==========================================
// RETRY PROJECT LOADING
// ==========================================

retryProjects.addEventListener("click", loadProjects);


// ==========================================
// INITIALIZE DASHBOARD
// ==========================================

async function initializeDashboard() {

    await loadProjects();

    // Fetch project information again for click handling
    // Project data is populated by the same API response below.

}


// ==========================================
// INITIALIZE
// ==========================================

loadProjects();