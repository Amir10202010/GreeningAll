from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)

@health_bp.route("/health", methods=["GET"])
def health():
    """
    Проверка статуса сервера.
    Возвращает JSON с success=True, если сервер работает.
    """
    return jsonify({"success": True, "status": "ok"})
