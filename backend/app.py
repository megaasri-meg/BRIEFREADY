from flask import Flask, jsonify
from flask_cors import CORS

from config.settings import Config

from routes.auth import auth_bp
from routes.projects import projects_bp
from routes.analysis import analysis_bp
from routes.briefs import briefs_bp
from routes.questionnaires import questionnaires_bp


def create_app():

    app = Flask(__name__)

    # ==========================================
    # APPLICATION CONFIGURATION
    # ==========================================

    app.config.from_object(Config)

    # ==========================================
    # CORS CONFIGURATION
    # ==========================================

    CORS(
    app,
    origins=[
    Config.FRONTEND_URL,
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:8080",
    "http://localhost:8080"
]
)

    # ==========================================
    # REGISTER API ROUTES
    # ==========================================

    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(briefs_bp)
    app.register_blueprint(questionnaires_bp)

    # ==========================================
    # HEALTH CHECK
    # ==========================================

    @app.route("/api/health", methods=["GET"])
    def health_check():

        return jsonify({
            "status": "success",
            "message": "BRIEFREADY backend is running."
        }), 200

    # ==========================================
    # GLOBAL ERROR HANDLING
    # ==========================================

    @app.errorhandler(404)
    def not_found(error):

        return jsonify({
            "status": "error",
            "message": "API endpoint not found."
        }), 404

    return app


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG
    )