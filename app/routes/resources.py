from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.entities import ActionLog, Resource

resources_bp = Blueprint("resources", __name__)


def serialize_resource(resource: Resource) -> dict:
    return {
        "id": resource.id,
        "value": float(resource.value),
        "classification": resource.classification,
        "resource_type_id": resource.resource_type_id,
    }


@resources_bp.post("")
def create_resource():
    data = request.get_json() or {}

    print(data)

    required_fields = ["value", "classification", "resource_type_id"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return jsonify({"error": f"Campos obrigatórios: {', '.join(missing_fields)}"}), 400

    resource = Resource(
        value=data["value"],
        classification=data["classification"],
        resource_type_id=data["resource_type_id"],
    )

    db.session.add(resource)
    db.session.add(ActionLog(action="RESOURCE_CREATED", details=f"Lançamento {resource.value} criado"))
    db.session.commit()

    return jsonify(serialize_resource(resource)), 201


@resources_bp.get("")
def list_resources():
    resources = Resource.query.order_by(Resource.id.asc()).all()
    return jsonify([serialize_resource(resource) for resource in resources]), 200


@resources_bp.get("/<int:resource_id>")
def get_resource(resource_id: int):
    resource = Resource.query.get_or_404(resource_id)
    return jsonify(serialize_resource(resource)), 200


@resources_bp.put("/<int:resource_id>")
def update_resource(resource_id: int):
    resource = Resource.query.get_or_404(resource_id)
    data = request.get_json() or {}

    if "value" in data:
        resource.value = data["value"]
    if "classification" in data:
        resource.classification = data["classification"]
    if "resource_type_id" in data:
        resource.resource_type_id = data["resource_type_id"]

    db.session.add(ActionLog(action="RESOURCE_UPDATED", details=f"Lançamento {resource.id} atualizado"))
    db.session.commit()

    return jsonify(serialize_resource(resource)), 200


@resources_bp.delete("/<int:resource_id>")
def delete_resource(resource_id: int):
    resource = Resource.query.get_or_404(resource_id)
    db.session.delete(resource)
    db.session.add(ActionLog(action="RESOURCE_DELETED", details=f"Lançamento {resource_id} removido"))
    db.session.commit()

    return jsonify({"message": "Lançamento removido"}), 200