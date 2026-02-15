from flask import Blueprint, request, jsonify

from services.ai_service import get_connection_status, analyze_with_ai

bp = Blueprint("ai", __name__)


@bp.route("/ai/status", methods=["GET"])
def ai_status():
    status = get_connection_status()
    return jsonify(status)


@bp.route("/ai/analyze", methods=["POST"])
def ai_analyze():
    data = request.get_json(silent=True) or {}
    query = data.get("query", "")
    table_columns = data.get("table_columns", [])
    table_rows = data.get("table_rows", [])
    total_rows = data.get("total_rows", 0)
    analysis = data.get("analysis")
    provider = data.get("provider", "gigachat")
    provider_used, answer = analyze_with_ai(
        query=query,
        table_columns=table_columns,
        table_rows=table_rows,
        total_rows=total_rows,
        analysis=analysis,
        provider=provider,
    )
    return jsonify({"provider": provider_used, "answer": answer})
