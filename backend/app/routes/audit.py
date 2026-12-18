
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditRecord
from app.schemas import AuditCreate, AuditResponse

router = APIRouter()


@router.post(
    "/",
    response_model=AuditResponse,
    status_code=status.HTTP_201_CREATED
)
def create_audit_record(
    data: AuditCreate,
    db: Session = Depends(get_db)
):
    record = AuditRecord(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/", response_model=list[AuditResponse])
def get_audit_records(db: Session = Depends(get_db)):
    return db.query(AuditRecord).order_by(
        AuditRecord.id.desc()
    ).all()


@router.get("/{audit_id}", response_model=AuditResponse)
def get_audit_record(
    audit_id: int,
    db: Session = Depends(get_db)
):
    record = db.query(AuditRecord).filter(
        AuditRecord.id == audit_id
    ).first()

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audit record not found."
        )

    return record
