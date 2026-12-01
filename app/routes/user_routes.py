from flask import Blueprint, jsonify, request

from app.services import user_service
from app.services.user_service import EmailAlreadyExistsError

user_bp = Blueprint("users", __name__, url_prefix="/api/users")


@user_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if (
        not isinstance(name, str)
        or not name.strip()
        or not isinstance(email, str)
        or not email.strip()
        or not isinstance(password, str)
        or not password
    ):
        return jsonify({"error": "name, email, and password are required"}), 400

    try:
        user = user_service.register_user(
            name.strip(), email.strip().lower(), password
        )
    except EmailAlreadyExistsError as err:
        return jsonify({"error": str(err)}), 409

    return (
        jsonify(
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
        ),
        201,
    )
