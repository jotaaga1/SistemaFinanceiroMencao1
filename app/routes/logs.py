from flask import Blueprint, jsonify

from app.models.entities import ActionLog


logs_bp = Blueprint("logs", __name__)


@logs_bp.get("")
def list_logs():
    logs = ActionLog.query.order_by(ActionLog.created_at.desc()).all()
    return (
        jsonify(
            [
                {
                    "id": log.id,
                    "action": log.action,
                    "details": log.details,
                    "created_at": log.created_at.isoformat(),
                }
                for log in logs
            ]
        ),
        200,
    )
