// ==========================================
// BRIEFREADY AUTHENTICATION
// ==========================================

const API_BASE_URL = "https://briefready-backend-fihr.onrender.com/api";


// ==========================================
// REGISTRATION
// ==========================================

const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const fullName = document.getElementById("fullName").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        const button = registerForm.querySelector("button[type='submit']");

        if (!fullName || !email || !password) {
            alert("All fields are compulsory. Please fill in every field.");
            return;
        }

        if (fullName.length < 3) {
            alert("Full name must contain at least 3 characters.");
            return;
        }

        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailPattern.test(email)) {
            alert("Please enter a valid email address.");
            return;
        }

        if (password.length < 8) {
            alert("Password must contain at least 8 characters.");
            return;
        }

        button.disabled = true;
        button.textContent = "Creating account...";

        try {

            const response = await fetch(`${API_BASE_URL}/auth/register`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    fullName: fullName,
                    email: email,
                    password: password
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Registration failed.");
            }

            alert("Registration successful! Please log in.");

            window.location.href = "login.html";

        } catch (error) {

            alert(error.message || "Unable to connect to the server.");

        } finally {

            button.disabled = false;
            button.textContent = "Create Account";

        }

    });

}


// ==========================================
// LOGIN
// ==========================================

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        const button = loginForm.querySelector("button[type='submit']");

        if (!email || !password) {
            alert("Email address and password are compulsory.");
            return;
        }

        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailPattern.test(email)) {
            alert("Please enter a valid email address.");
            return;
        }

        button.disabled = true;
        button.textContent = "Logging in...";

        try {

            const response = await fetch(`${API_BASE_URL}/auth/login`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email: email,
                    password: password
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Login failed.");
            }

            if (!data.accessToken || !data.user) {
                throw new Error("Authentication response is incomplete. Please try again.");
            }

            localStorage.setItem("briefreadyToken", data.accessToken);

            localStorage.setItem("briefreadyUser", JSON.stringify(data.user));

            alert("Login successful!");

            window.location.href = "dashboard.html";

        } catch (error) {

            alert(error.message || "Unable to connect to the server.");

        } finally {

            button.disabled = false;
            button.textContent = "Log In";

        }

    });

}


// ==========================================
// FORGOT PASSWORD
// ==========================================

const forgotPasswordForm = document.getElementById("forgotPasswordForm");

if (forgotPasswordForm) {

    forgotPasswordForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email = document.getElementById("email").value.trim();

        const button = forgotPasswordForm.querySelector("button[type='submit']");

        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailPattern.test(email)) {
            alert("Please enter a valid email address.");
            return;
        }

        button.disabled = true;
        button.textContent = "Sending reset link...";

        try {

            const response = await fetch(`${API_BASE_URL}/auth/forgot-password`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email: email
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Unable to send reset link.");
            }

            alert(
                data.message ||
                "If an account exists with this email, a password reset link will be sent."
            );

        } catch (error) {

            alert(error.message || "Unable to connect to the server.");

        } finally {

            button.disabled = false;
            button.textContent = "Send Reset Link";

        }

    });

}


// ==========================================
// RESET PASSWORD
// ==========================================

const resetPasswordForm = document.getElementById("resetPasswordForm");

if (resetPasswordForm) {

    // Read recovery information from the URL fragment
    const urlParams = new URLSearchParams(
        window.location.hash.substring(1)
    );

    const accessToken = urlParams.get("access_token");
    const refreshToken = urlParams.get("refresh_token");
    const recoveryType = urlParams.get("type");

    const recoveryError = urlParams.get("error_description");

    // Remove sensitive recovery tokens from the browser URL
    window.history.replaceState(
        null,
        document.title,
        window.location.pathname + window.location.search
    );

    // Handle recovery link errors
    if (recoveryError) {

        alert("Password recovery link error: " + recoveryError);

    }

    resetPasswordForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const newPassword = document.getElementById("newPassword").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        const button = resetPasswordForm.querySelector("button[type='submit']");

        // Validate recovery session
        if (
            !accessToken ||
            !refreshToken ||
            recoveryType !== "recovery"
        ) {

            alert("Invalid or expired password reset link. Please request a new one.");
            return;

        }

        // Validate password
        if (newPassword.length < 8) {

            alert("Password must contain at least 8 characters.");
            return;

        }

        // Confirm password
        if (newPassword !== confirmPassword) {

            alert("Passwords do not match.");
            return;

        }

        button.disabled = true;
        button.textContent = "Updating password...";

        try {

            const response = await fetch(`${API_BASE_URL}/auth/reset-password`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    accessToken: accessToken,
                    refreshToken: refreshToken,
                    newPassword: newPassword
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Password reset failed.");
            }

            alert("Your password has been updated successfully. Please log in.");

            window.location.href = "login.html";

        } catch (error) {

            alert(error.message || "Unable to reset your password.");

        } finally {

            button.disabled = false;
            button.textContent = "Update Password";

        }

    });

}
// ==========================================
// SHOW / HIDE PASSWORD
// ==========================================

document.querySelectorAll(".toggle-password").forEach(function (toggleButton) {

    toggleButton.addEventListener("click", function () {

        const wrapper = toggleButton.closest(".password-input-wrapper");
        const passwordInput = wrapper.querySelector("input");

        const isPasswordHidden = passwordInput.type === "password";

        // Toggle password visibility
        passwordInput.type = isPasswordHidden ? "text" : "password";

        // Update accessibility information
        toggleButton.setAttribute(
            "aria-label",
            isPasswordHidden ? "Hide password" : "Show password"
        );

        toggleButton.setAttribute(
            "aria-pressed",
            isPasswordHidden ? "true" : "false"
        );

        // Update eye icon
        toggleButton.innerHTML = isPasswordHidden
            ? `
                <svg class="eye-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round">

                    <path d="M3 3l18 18"/>
                    <path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/>
                    <path d="M9.9 5.2A10.5 10.5 0 0 1 12 5c6.4 0 10 7 10 7a15.8 15.8 0 0 1-4 4.8"/>
                    <path d="M6.2 6.2C3.5 8.1 2 12 2 12s3.6 7 10 7a10 10 0 0 0 3-.5"/>

                </svg>
            `
            : `
                <svg class="eye-icon"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round">

                    <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/>
                    <circle cx="12" cy="12" r="3"/>

                </svg>
            `;

    });

});