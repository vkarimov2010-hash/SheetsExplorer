from flask import Blueprint, jsonify

from storage import clear_data

bp = Blueprint("reset", __name__)


@bp.route("/reset", methods=["POST"])
def reset():
    clear_data()
    return jsonify({"ok": True})