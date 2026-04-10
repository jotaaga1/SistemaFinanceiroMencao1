from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.entities import ActionLog, Reservation
from app.services.reservation_service import (
    has_conflict,
    parse_datetime,
    resource_exists_and_active,
    validate_interval,
)


reservations_bp = Blueprint("reservations", __name__)


def serialize_reservation(reservation: Reservation) -> dict:
    return {
        "id": reservation.id,
        "user_id": reservation.user_id,
        "resource_id": reservation.resource_id,
        "starts_at": reservation.starts_at.isoformat(),
        "ends_at": reservation.ends_at.isoformat(),
        "note": reservation.note,
        "created_at": reservation.created_at.isoformat(),
    }


@reservations_bp.post("")
def create_reservation():
    data = request.get_json() or {}

    required_fields = ["user_id", "resource_id", "starts_at", "ends_at"]
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Campos obrigatórios: {', '.join(missing_fields)}"}), 400

    try:
        starts_at = parse_datetime(data["starts_at"])
        ends_at = parse_datetime(data["ends_at"])
        validate_interval(starts_at, ends_at)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    resource_id = int(data["resource_id"])

    if not resource_exists_and_active(resource_id):
        return jsonify({"error": "Recurso não existe ou está inativo"}), 400

    if has_conflict(resource_id, starts_at, ends_at):
        return jsonify({"error": "Conflito de horário: já existe reserva no período para este recurso"}), 409

    reservation = Reservation(
        user_id=int(data["user_id"]),
        resource_id=resource_id,
        starts_at=starts_at,
        ends_at=ends_at,
        note=data.get("note"),
    )

    db.session.add(reservation)
    db.session.add(
        ActionLog(
            action="RESERVATION_CREATED",
            details=f"Reserva criada para recurso {resource_id} de {starts_at.isoformat()} até {ends_at.isoformat()}",
        )
    )
    db.session.commit()

    return jsonify(serialize_reservation(reservation)), 201


@reservations_bp.get("")
def list_reservations():
    reservations = Reservation.query.order_by(Reservation.starts_at.asc()).all()
    return jsonify([serialize_reservation(item) for item in reservations]), 200


@reservations_bp.get("/<int:reservation_id>")
def get_reservation(reservation_id: int):
    reservation = Reservation.query.get_or_404(reservation_id)
    return jsonify(serialize_reservation(reservation)), 200


@reservations_bp.put("/<int:reservation_id>")
def update_reservation(reservation_id: int):
    reservation = Reservation.query.get_or_404(reservation_id)
    data = request.get_json() or {}

    user_id = int(data.get("user_id", reservation.user_id))
    resource_id = int(data.get("resource_id", reservation.resource_id))

    try:
        starts_at = parse_datetime(data.get("starts_at", reservation.starts_at.isoformat()))
        ends_at = parse_datetime(data.get("ends_at", reservation.ends_at.isoformat()))
        validate_interval(starts_at, ends_at)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if not resource_exists_and_active(resource_id):
        return jsonify({"error": "Recurso não existe ou está inativo"}), 400

    if has_conflict(resource_id, starts_at, ends_at, ignore_reservation_id=reservation.id):
        return jsonify({"error": "Conflito de horário: já existe reserva no período para este recurso"}), 409

    reservation.user_id = user_id
    reservation.resource_id = resource_id
    reservation.starts_at = starts_at
    reservation.ends_at = ends_at
    reservation.note = data.get("note", reservation.note)

    db.session.add(ActionLog(action="RESERVATION_UPDATED", details=f"Reserva {reservation.id} atualizada"))
    db.session.commit()

    return jsonify(serialize_reservation(reservation)), 200


@reservations_bp.delete("/<int:reservation_id>")
def delete_reservation(reservation_id: int):
    reservation = Reservation.query.get_or_404(reservation_id)
    db.session.delete(reservation)
    db.session.add(ActionLog(action="RESERVATION_DELETED", details=f"Reserva {reservation_id} removida"))
    db.session.commit()

    return jsonify({"message": "Reserva removida"}), 200
