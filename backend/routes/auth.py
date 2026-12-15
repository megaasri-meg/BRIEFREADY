import logging
from config.settings import Config

from flask import Blueprint, request, jsonify

from services.supabase_service import get_supabase_client


logger = logging.getLogger(__name__)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# ==========================================
# REGISTER USER
# ==========================================

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid registration information is required."
        }), 400

    full_name = data.get("fullName")
    email = data.get("email")
    password = data.get("password")

    # Validate input types
    if not isinstance(full_name, str):
        return jsonify({
            "status": "error",
            "message": "Full name is required."
        }), 400

    if not isinstance(email, str):
        return jsonify({
            "status": "error",
            "message": "Valid email is required."
        }), 400

    if not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Password is required."
        }), 400

    # Normalize input
    full_name = full_name.strip()
    email = email.strip().lower()

    # Validate required fields
    if not full_name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "Full name, email and password are required."
        }), 400

    if len(full_name) > 100:
        return jsonify({
            "status": "error",
            "message": "Full name must not exceed 100 characters."
        }), 400

    if len(email) > 254:
        return jsonify({
            "status": "error",
            "message": "Email address is too long."
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    try:

        supabase = get_supabase_client()

        response = supabase.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "full_name": full_name
                }
            }
        })

        user = response.user
        session = response.session

        if not user:
            return jsonify({
                "status": "error",
                "message": "Registration could not be completed."
            }), 400

        return jsonify({
            "status": "success",
            "message": (
                "Registration successful. Please verify your email."
                if not session else "Registration successful."
            ),
            "user": {
                "id": str(user.id),
                "email": user.email,
                "fullName": user.user_metadata.get("full_name", "")
            },
            "accessToken": session.access_token if session else None
        }), 201

    except Exception:

        logger.exception("User registration failed.")

        return jsonify({
            "status": "error",
            "message": "Registration could not be completed. Please try again."
        }), 400


# ==========================================
# LOGIN USER
# ==========================================

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid login information is required."
        }), 400

    email = data.get("email")
    password = data.get("password")

    # Validate input types
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    if len(email) > 254:
        return jsonify({
            "status": "error",
            "message": "Invalid email or password."
        }), 401

    try:

        supabase = get_supabase_client()

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user
        session = response.session

        if not user or not session:
            return jsonify({
                "status": "error",
                "message": "Invalid email or password."
            }), 401

        return jsonify({
            "status": "success",
            "message": "Login successful.",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "fullName": user.user_metadata.get("full_name", "")
            },
            "accessToken": session.access_token,
            "refreshToken": session.refresh_token
        }), 200

    except Exception:

        logger.exception("User login failed.")

        return jsonify({
            "status": "error",
            "message": "Invalid email or password."
        }), 401


# ==========================================
# REQUEST PASSWORD RESET
# ==========================================

@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "A valid email address is required."
        }), 400

    email = data.get("email")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "status": "error",
            "message": "A valid email address is required."
        }), 400

    email = email.strip().lower()

    try:

        supabase = get_supabase_client(flow_type="implicit")

        supabase.auth.reset_password_for_email(
            email,
            options={
                "redirect_to": (
                    f"{Config.FRONTEND_URL.rstrip('/')}/reset-password.html"
                )
            }
        )

        return jsonify({
            "status": "success",
            "message": (
                "If an account exists with this email, "
                "a password reset link will be sent."
            )
        }), 200

    except Exception as error:

        logger.exception("Password reset request failed.")

        # Handle Supabase email rate limits
        if "rate limit exceeded" in str(error).lower():

            return jsonify({
                "status": "error",
                "message": (
                    "Too many password reset requests. "
                    "Please wait before trying again."
                )
            }), 429

        return jsonify({
            "status": "error",
            "message": "Unable to process your request. Please try again."
        }), 500


# ==========================================
# UPDATE PASSWORD
# ==========================================

@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid password reset information."
        }), 400

    access_token = data.get("accessToken")
    refresh_token = data.get("refreshToken")
    new_password = data.get("newPassword")

    if not all(
        isinstance(value, str) and value.strip()
        for value in [access_token, refresh_token, new_password]
    ):
        return jsonify({
            "status": "error",
            "message": "All required fields must be provided."
        }), 400

    if len(new_password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    try:

        supabase = get_supabase_client()

        supabase.auth.set_session(
            access_token,
            refresh_token
        )

        supabase.auth.update_user({
            "password": new_password
        })

        return jsonify({
            "status": "success",
            "message": "Your password has been updated successfully."
        }), 200

    except Exception:

        logger.exception("Password update failed.")

        return jsonify({
            "status": "error",
            "message": "Password reset failed. Please request a new reset link."
        }), 400
