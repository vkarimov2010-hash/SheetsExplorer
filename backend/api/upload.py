from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os

from storage import set_data
from services.parser import parse_file

bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {"xlsx", "xls", "csv", "pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@bp.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "Файл не выбран"}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "Файл не выбран"}), 400
    if not allowed_file(f.filename):
        return jsonify({"error": "Допустимые форматы: .xlsx, .csv, .pdf"}), 400
    try:
        filename = secure_filename(f.filename) or "upload"
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        path = os.path.join(upload_folder, filename)
        f.save(path)
        df, file_type = parse_file(path)
        set_data(df, file_type)
        return jsonify({
            "rows": len(df),
            "columns": list(df.columns),
            "file_type": file_type,
        })
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Ошибка обработки файла: {e}"}), 500
