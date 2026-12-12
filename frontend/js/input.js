// ==========================================
// BRIEFREADY - PROJECT CREATION AND ANALYSIS
// ==========================================

const projectForm = document.getElementById("projectForm");

const token = localStorage.getItem("briefreadyToken");


// ==========================================
// AUTHENTICATION CHECK
// ==========================================

if (!token) {
    window.location.replace("login.html");
}


// ==========================================
// PROJECT FORM SUBMISSION
// ==========================================

projectForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const projectName = document.getElementById("projectName").value.trim();

    const projectDescription = document.getElementById("projectDescription").value.trim();

    const submitButton = projectForm.querySelector("button[type='submit']");

    if (!projectName || !projectDescription) {
        alert("Please complete both fields.");
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Creating Project...";

    let savedProject = null;

    try {

        // STEP 1: CREATE PROJECT

        const createResponse = await fetch(`${API_BASE_URL}/projects`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },

            body: JSON.stringify({
                project_name: projectName,
                original_request: projectDescription
            })

        });

        const createData = await createResponse.json();

        if (createResponse.status === 401) {
            throw new Error("Your session has expired. Please log in again.");
        }

        if (!createResponse.ok) {
            throw new Error(createData.message || "Project creation failed.");
        }

        savedProject = createData.project;

        if (!savedProject || !savedProject.project_id) {
            throw new Error("Project creation response is incomplete.");
        }

        // Preserve project information
        sessionStorage.setItem(
            "briefreadyCurrentProject",
            JSON.stringify({
                projectId: savedProject.project_id,
                projectName: savedProject.project_name,
                projectDescription: savedProject.original_request
            })
        );


        // STEP 2: SEND PROJECT TO GEMINI

        submitButton.textContent = "Analysing Requirements...";

        const analysisResponse = await fetch(
            `${API_BASE_URL}/projects/${savedProject.project_id}/analyze`,
            {
                method: "POST",

                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const analysisData = await analysisResponse.json();

        if (analysisResponse.status === 401) {
            throw new Error("Your session has expired. Please log in again.");
        }

        if (!analysisResponse.ok) {
            throw new Error(
                analysisData.message || "Project analysis failed."
            );
        }


        // STEP 3: SAVE ANALYSIS RESPONSE

        sessionStorage.setItem(
            "briefreadyAnalysis",
            JSON.stringify(analysisData.analysis)
        );

        alert("Project created and requirements analysed successfully!");

        // STEP 4: OPEN RESULTS PAGE

        window.location.href = "results.html";


    } catch (error) {

        console.error("Project workflow error:", error);

        if (error.message.includes("session has expired")) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            alert(error.message);

            window.location.href = "login.html";

        } else if (savedProject) {

            alert(
                "Your project was saved successfully, but AI analysis failed.\n\n" +
                error.message +
                "\n\nYour project is still saved in the dashboard."
            );

        } else {

            alert(error.message || "Unable to create your project.");

        }

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Analyse Requirements →";

    }

});