from datetime import datetime

from app.models.entities import Reservation, Resource


def parse_datetime(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("Formato de data inválido. Use ISO 8601, por exemplo: 2026-03-27T14:00:00") from exc


def validate_interval(starts_at: datetime, ends_at: datetime) -> None:
    if ends_at <= starts_at:
        raise ValueError("A data final deve ser maior que a data inicial")


def resource_exists_and_active(resource_id: int) -> bool:
    resource = Resource.query.get(resource_id)
    return bool(resource and resource.is_active)


def has_conflict(resource_id: int, starts_at: datetime, ends_at: datetime, ignore_reservation_id: int | None = None) -> bool:
    query = Reservation.query.filter(
        Reservation.resource_id == resource_id,
        Reservation.starts_at < ends_at,
        Reservation.ends_at > starts_at,
    )

    if ignore_reservation_id is not None:
        query = query.filter(Reservation.id != ignore_reservation_id)

    return query.first() is not None
