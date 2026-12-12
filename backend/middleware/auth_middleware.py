import logging
from functools import wraps

from flask import request, jsonify, g

from services.supabase_service import get_supabase_client


logger = logging.getLogger(__name__)


def require_auth(route_function):

    @wraps(route_function)
    def decorated_function(*args, **kwargs):

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({
                "status": "error",
                "message": "Authentication token is required."
            }), 401

        access_token = auth_header.split(" ", 1)[1].strip()

        if not access_token:
            return jsonify({
                "status": "error",
                "message": "Invalid authentication token."
            }), 401

        try:
            supabase = get_supabase_client()

            response = supabase.auth.get_user(access_token)
            user = response.user

            if not user:
                return jsonify({
                    "status": "error",
                    "message": "Invalid or expired token."
                }), 401

            g.current_user = user
            g.access_token = access_token

        except Exception:
            logger.exception("Authentication verification failed.")

            return jsonify({
                "status": "error",
                "message": "Invalid or expired token."
            }), 401

        return route_function(*args, **kwargs)

    return decorated_function