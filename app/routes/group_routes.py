from flask import Blueprint, jsonify, request

from app.services import balance_service, group_service
from app.services.group_service import (
    AlreadyMemberError,
    GroupNotFoundError,
    UserNotFoundError,
)

group_bp = Blueprint("groups", __name__, url_prefix="/api/groups")


@group_bp.route("", methods=["POST"])
def create_group():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    created_by = data.get("created_by")

    if (
        not isinstance(name, str)
        or not name.strip()
        or isinstance(created_by, bool)
        or not isinstance(created_by, int)
    ):
        return jsonify({"error": "name and created_by (integer) are required"}), 400

    try:
        group = group_service.create_group(name, created_by)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except UserNotFoundError as err:
        return jsonify({"error": str(err)}), 404

    return jsonify(group.to_dict()), 201


@group_bp.route("/<int:group_id>", methods=["GET"])
def get_group(group_id):
    try:
        group = group_service.get_group(group_id)
    except GroupNotFoundError as err:
        return jsonify({"error": str(err)}), 404

    return jsonify(group.to_dict()), 200


@group_bp.route("/<int:group_id>/members", methods=["POST"])
def add_member(group_id):
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")

    if isinstance(user_id, bool) or not isinstance(user_id, int):
        return jsonify({"error": "user_id (integer) is required"}), 400

    try:
        member = group_service.add_member(group_id, user_id)
    except (GroupNotFoundError, UserNotFoundError) as err:
        return jsonify({"error": str(err)}), 404
    except AlreadyMemberError as err:
        return jsonify({"error": str(err)}), 409

    return (
        jsonify(
            {
                "id": member.id,
                "group_id": member.group_id,
                "user_id": member.user_id,
                "joined_at": (
                    member.joined_at.isoformat() if member.joined_at else None
                ),
            }
        ),
        201,
    )


@group_bp.route("/<int:group_id>/balances", methods=["GET"])
def get_group_balances(group_id):
    try:
        result = balance_service.get_group_balances(group_id)
    except GroupNotFoundError as err:
        return jsonify({"error": str(err)}), 404

    return jsonify(result), 200
