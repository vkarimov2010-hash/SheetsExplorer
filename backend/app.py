"""
Точка входа Flask-приложения SheetsExplorer.
"""
from flask import Flask
from flask_cors import CORS

from config import UPLOAD_FOLDER, MAX_CONTENT_LENGTH, CORS_ORIGINS
from api import register_blueprints


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
    app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
    CORS(app, origins=CORS_ORIGINS, supports_credentials=True)
    register_blueprints(app)

    @app.route("/")
    def index():
        return (
            "<p>Backend SheetsExplorer. API: <a href='/api/table'>/api/table</a>, "
            "<a href='/api/analysis'>/api/analysis</a>, …</p>"
            "<p>Интерфейс: откройте <strong>http://localhost:5173</strong></p>",
            200,
            {"Content-Type": "text/html; charset=utf-8"},
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
