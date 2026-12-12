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

        // Validate mandatory fields
        if (!fullName || !email || !password) {
            alert("All fields are compulsory. Please fill in every field.");
            return;
        }

        // Validate full name
        if (fullName.length < 3) {
            alert("Full name must contain at least 3 characters.");
            return;
        }

        // Validate email format
        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailPattern.test(email)) {
            alert("Please enter a valid email address.");
            return;
        }

        // Validate password length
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

        // Validate mandatory fields
        if (!email || !password) {
            alert("Email address and password are compulsory.");
            return;
        }

        // Validate email format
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

            // Store authentication token
            localStorage.setItem("briefreadyToken", data.accessToken);

            // Store user information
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