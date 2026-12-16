// ==========================================
// BRIEFREADY SETTINGS
// ==========================================

console.log("BRIEFREADY SETTINGS JS LOADED");


// ==========================================
// AUTHENTICATION
// ==========================================

const token = localStorage.getItem("briefreadyToken");

if (!token) {
    window.location.replace("login.html");
}


// ==========================================
// ELEMENTS
// ==========================================

const logoutButton = document.getElementById("logoutButton");

const googleStatusIndicator =
    document.getElementById("googleStatusIndicator");

const googleStatusHeading =
    document.getElementById("googleStatusHeading");

const googleStatusMessage =
    document.getElementById("googleStatusMessage");

const googleAccountDetails =
    document.getElementById("googleAccountDetails");

const googleAccountEmail =
    document.getElementById("googleAccountEmail");

const connectGoogleButton =
    document.getElementById("connectGoogleButton");

const disconnectGoogleButton =
    document.getElementById("disconnectGoogleButton");

const googleSettingsFeedback =
    document.getElementById("googleSettingsFeedback");


// ==========================================
// LOGOUT
// ==========================================

logoutButton.addEventListener("click", function () {

    localStorage.removeItem("briefreadyToken");
    localStorage.removeItem("briefreadyUser");

    window.location.replace("index.html");

});


// ==========================================
// GOOGLE CONNECTION STATUS
// ==========================================

async function loadGoogleConnectionStatus() {

    googleStatusHeading.textContent = "Checking connection...";

    googleStatusMessage.textContent =
        "Retrieving your Google account connection status.";

    connectGoogleButton.disabled = true;

    try {

        const response = await fetch(
            `${API_BASE_URL}/questionnaires/google/status`,
            {
                method: "GET",

                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            window.location.replace("login.html");
            return;

        }

        if (!response.ok) {
            throw new Error(
                data.message || "Unable to check Google connection."
            );
        }

        if (data.connected) {

            googleStatusIndicator.style.background = "#3b9b65";

            googleStatusHeading.textContent =
                "Google account connected";

            googleStatusMessage.textContent =
                "Your Google account is ready to be used with BRIEFREADY.";

            googleAccountDetails.hidden = false;

            googleAccountEmail.textContent =
                data.google_account_email || "Connected account";

            connectGoogleButton.hidden = true;
            disconnectGoogleButton.hidden = false;

        } else {

            googleStatusIndicator.style.background = "#d6a84f";

            googleStatusHeading.textContent =
                "Google account not connected";

            googleStatusMessage.textContent =
                "Connect your Google account to enable Google Forms integration.";

            googleAccountDetails.hidden = true;

            connectGoogleButton.hidden = false;
            disconnectGoogleButton.hidden = true;

            connectGoogleButton.textContent =
                "Connect Google Account";

        }

    } catch (error) {

        console.error("Google connection status error:", error);

        googleStatusHeading.textContent =
            "Unable to check connection";

        googleStatusMessage.textContent =
            error.message || "Please try again later.";

        googleSettingsFeedback.textContent =
            "Could not retrieve Google account status.";

    } finally {

        connectGoogleButton.disabled = false;

    }

}


// ==========================================
// CONNECT GOOGLE ACCOUNT
// ==========================================

connectGoogleButton.addEventListener("click", async function () {

    connectGoogleButton.disabled = true;

    connectGoogleButton.textContent = "Connecting...";

    googleSettingsFeedback.textContent = "";

    try {

        const response = await fetch(
            `${API_BASE_URL}/questionnaires/google/connect`,
            {
                method: "POST",

                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            window.location.replace("login.html");
            return;

        }

        if (!response.ok) {
            throw new Error(
                data.message || "Unable to start Google connection."
            );
        }

        if (!data.authorization_url) {
            throw new Error("Google authorization URL was not returned.");
        }

        // Redirect to Google's secure authorization page.
        window.location.assign(data.authorization_url);

    } catch (error) {

        console.error("Google connection error:", error);

        googleSettingsFeedback.textContent =
            error.message || "Unable to connect Google account.";

        connectGoogleButton.disabled = false;

        connectGoogleButton.textContent =
            "Connect Google Account";

    }

});


// ==========================================
// DISCONNECT GOOGLE ACCOUNT
// ==========================================

disconnectGoogleButton.addEventListener("click", async function () {

    const confirmed = window.confirm(
        "Are you sure you want to disconnect your Google account?"
    );

    if (!confirmed) return;

    disconnectGoogleButton.disabled = true;

    googleSettingsFeedback.textContent = "";

    try {

        const response = await fetch(
            `${API_BASE_URL}/questionnaires/google/disconnect`,
            {
                method: "DELETE",

                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const data = await response.json();

        if (response.status === 401) {

            localStorage.removeItem("briefreadyToken");
            localStorage.removeItem("briefreadyUser");

            window.location.replace("login.html");
            return;

        }

        if (!response.ok) {
            throw new Error(
                data.message || "Unable to disconnect Google account."
            );
        }

        googleSettingsFeedback.textContent =
            "Google account disconnected successfully.";

        await loadGoogleConnectionStatus();

    } catch (error) {

        console.error("Google disconnection error:", error);

        googleSettingsFeedback.textContent =
            error.message || "Unable to disconnect Google account.";

    } finally {

        disconnectGoogleButton.disabled = false;

    }

});


// ==========================================
// GOOGLE OAUTH CALLBACK
// ==========================================

async function handleGoogleOAuthCallback() {

    const params = new URLSearchParams(window.location.search);

    const oauthStatus = params.get("google_oauth");

    // Remove OAuth status from the browser URL.
    if (oauthStatus) {

        window.history.replaceState(
            null,
            document.title,
            window.location.pathname
        );

    }

    if (oauthStatus === "success") {

        googleSettingsFeedback.textContent =
            "Google account connected successfully.";

    } else if (oauthStatus === "error") {

        googleSettingsFeedback.textContent =
            "Google authorization failed. Please try again.";

    } else if (oauthStatus === "invalid") {

        googleSettingsFeedback.textContent =
            "Invalid or expired Google authorization. Please try again.";

    } else if (oauthStatus) {

        googleSettingsFeedback.textContent =
            "Unexpected Google authorization response.";

    }

    // Retrieve the latest connection status.
    await loadGoogleConnectionStatus();

}


// ==========================================
// INITIALIZE SETTINGS
// ==========================================

if (token) {
    handleGoogleOAuthCallback();
}