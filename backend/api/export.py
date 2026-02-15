import base64
from flask import Blueprint, request, Response

from storage import get_data, has_data
from services.analyzer import analyze
from services.charts import build_charts
from services.pdf_export import build_pdf

bp = Blueprint("export", __name__)


@bp.route("/export/pdf", methods=["POST"])
def export_pdf():
    if not has_data():
        return ("Сначала загрузите файл", 400)
    data = request.get_json(silent=True) or {}
    include_table = data.get("include_table", True)
    include_analysis = data.get("include_analysis", True)
    include_charts = data.get("include_charts", True)
    table_rows = max(1, min(500, data.get("table_rows", 100)))
    ai_answer = data.get("ai_answer", "") or ""
    ai_provider = data.get("ai_provider", "") or ""

    df = get_data()
    analysis_dict = analyze(df) if include_analysis else {}
    chart_items = build_charts(df) if include_charts else []
    chart_images = []
    for item in chart_items:
        b64 = item.get("image_base64")
        if b64:
            chart_images.append(base64.b64decode(b64))
    if not include_table:
        table_rows = 0
    pdf_bytes = build_pdf(
        df,
        analysis_dict,
        chart_images,
        table_rows=table_rows,
        ai_answer=ai_answer,
        ai_provider=ai_provider,
    )
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="sheetsexplorer_export.pdf"'},
    )
