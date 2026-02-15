from flask import Blueprint, jsonify

from storage import get_data, has_data
from services.charts import build_charts

bp = Blueprint("charts", __name__)


@bp.route("/charts", methods=["GET"])
def charts():
    if not has_data():
        return jsonify({"error": "Сначала загрузите файл"}), 400
    df = get_data()
    charts_list = build_charts(df)
    return jsonify({"charts": charts_list})
