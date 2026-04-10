from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.entities import ActionLog, User


users_bp = Blueprint("users", __name__)


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }


@users_bp.post("")
def create_user():
    data = request.get_json() or {}
    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Campos obrigatórios: name, email"}), 400

    user = User(name=name, email=email)
    db.session.add(user)
    db.session.add(ActionLog(action="USER_CREATED", details=f"Usuário {email} criado"))

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "E-mail já cadastrado"}), 409

    return jsonify(serialize_user(user)), 201


@users_bp.get("")
def list_users():
    users = User.query.order_by(User.id.asc()).all()
    return jsonify([serialize_user(user) for user in users]), 200


@users_bp.get("/<int:user_id>")
def get_user(user_id: int):
    user = User.query.get_or_404(user_id)
    return jsonify(serialize_user(user)), 200


@users_bp.put("/<int:user_id>")
def update_user(user_id: int):
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}

    if "name" in data:
        user.name = data["name"]
    if "email" in data:
        user.email = data["email"]

    db.session.add(ActionLog(action="USER_UPDATED", details=f"Usuário {user.id} atualizado"))

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "E-mail já cadastrado"}), 409

    return jsonify(serialize_user(user)), 200


@users_bp.delete("/<int:user_id>")
def delete_user(user_id: int):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.add(ActionLog(action="USER_DELETED", details=f"Usuário {user_id} removido"))
    db.session.commit()

    return jsonify({"message": "Usuário removido"}), 200
