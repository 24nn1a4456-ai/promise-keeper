
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ResolutionRecord, Ticket
from app.schemas import ResolutionCreate, ResolutionResponse

router = APIRouter()


@router.post(
    "/",
    response_model=ResolutionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_resolution(
    data: ResolutionCreate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == data.ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support ticket not found."
        )

    resolution = ResolutionRecord(**data.model_dump())
    db.add(resolution)

    db.commit()
    db.refresh(resolution)

    return resolution


@router.get("/", response_model=list[ResolutionResponse])
def get_resolutions(db: Session = Depends(get_db)):
    return db.query(ResolutionRecord).order_by(
        ResolutionRecord.id
    ).all()


@router.get("/{resolution_id}", response_model=ResolutionResponse)
def get_resolution(
    resolution_id: int,
    db: Session = Depends(get_db)
):
    resolution = db.query(ResolutionRecord).filter(
        ResolutionRecord.id == resolution_id
    ).first()

    if resolution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resolution record not found."
        )

    return resolution
