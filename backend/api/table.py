import pandas as pd
from flask import Blueprint, request, jsonify

from storage import get_data, has_data

bp = Blueprint("table", __name__)


@bp.route("/table", methods=["GET"])
def table():
    if not has_data():
        return jsonify({"error": "Сначала загрузите файл"}), 400
    df = get_data()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = max(1, min(100, request.args.get("per_page", 25, type=int)))
    total = len(df)
    start = (page - 1) * per_page
    end = start + per_page
    slice_df = df.iloc[start:end]
    columns = list(slice_df.columns)
    rows = slice_df.values.tolist()

    def to_native(x):
        if pd.isna(x):
            return None
        if hasattr(x, "item"):
            return x.item()
        return x

    for i, row in enumerate(rows):
        rows[i] = [to_native(x) for x in row]

    return jsonify({
        "columns": columns,
        "rows": rows,
        "total_rows": total,
        "page": page,
        "per_page": per_page,
    })
