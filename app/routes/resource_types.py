from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.entities import ActionLog, ResourceType


resource_types_bp = Blueprint("resource_types", __name__)


def serialize_resource_type(resource_type: ResourceType) -> dict:
    return {
        "id": resource_type.id,
        "name": resource_type.name,
        "description": resource_type.description,
    }


@resource_types_bp.post("")
def create_resource_type():
    data = request.get_json() or {}
    name = data.get("name")

    if not name:
        return jsonify({"error": "Campo obrigatório: name"}), 400

    resource_type = ResourceType(name=name, description=data.get("description"))
    db.session.add(resource_type)
    db.session.add(ActionLog(action="RESOURCE_TYPE_CREATED", details=f"Tipo {name} criado"))

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Tipo já cadastrado"}), 409

    return jsonify(serialize_resource_type(resource_type)), 201


@resource_types_bp.get("")
def list_resource_types():
    resource_types = ResourceType.query.order_by(ResourceType.id.asc()).all()
    return jsonify([serialize_resource_type(item) for item in resource_types]), 200


@resource_types_bp.get("/<int:resource_type_id>")
def get_resource_type(resource_type_id: int):
    resource_type = ResourceType.query.get_or_404(resource_type_id)
    return jsonify(serialize_resource_type(resource_type)), 200


@resource_types_bp.put("/<int:resource_type_id>")
def update_resource_type(resource_type_id: int):
    resource_type = ResourceType.query.get_or_404(resource_type_id)
    data = request.get_json() or {}

    if "name" in data:
        resource_type.name = data["name"]
    if "description" in data:
        resource_type.description = data["description"]

    db.session.add(ActionLog(action="RESOURCE_TYPE_UPDATED", details=f"Tipo {resource_type_id} atualizado"))

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Tipo já cadastrado"}), 409

    return jsonify(serialize_resource_type(resource_type)), 200


@resource_types_bp.delete("/<int:resource_type_id>")
def delete_resource_type(resource_type_id: int):
    resource_type = ResourceType.query.get_or_404(resource_type_id)
    db.session.delete(resource_type)
    db.session.add(ActionLog(action="RESOURCE_TYPE_DELETED", details=f"Tipo {resource_type_id} removido"))
    db.session.commit()

    return jsonify({"message": "Tipo de recurso removido"}), 200
