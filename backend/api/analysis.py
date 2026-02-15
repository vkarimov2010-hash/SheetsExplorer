from flask import Blueprint, jsonify

from storage import get_data, has_data
from services.analyzer import analyze

bp = Blueprint("analysis", __name__)


@bp.route("/analysis", methods=["GET"])
def get_analysis():
    if not has_data():
        return jsonify({"error": "Сначала загрузите файл"}), 400
    df = get_data()
    result = analyze(df)
    return jsonify(result)
