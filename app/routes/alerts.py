from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.models import Alert, User
from app.models.schemas import AlertResponse
from app.routes.dependencies import get_current_user

router = APIRouter()


@router.get("/", response_model=list[AlertResponse])
def get_alerts(
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Alert).filter(
        Alert.user_id == current_user.id
    )

    if unread_only:
        query = query.filter(Alert.is_read == False)

    return query.order_by(Alert.created_at.desc()).all()


@router.patch("/{alert_id}/read", response_model=AlertResponse)
def mark_alert_read(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    alert.is_read = True
    db.commit()
    db.refresh(alert)

    return alert