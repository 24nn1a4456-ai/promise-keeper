
import logging

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    Commitment,
    Customer,
    Ticket,
    Refund,
    AuditRecord,
)
from app.schemas import (
    CommitmentCreate,
    CommitmentUpdate,
    CommitmentResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/",
    response_model=CommitmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_commitment(
    commitment_data: CommitmentCreate,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == commitment_data.customer_id
    ).first()

    if customer is None:
        raise HTTPException(404, "Customer not found.")

    ticket = db.query(Ticket).filter(
        Ticket.id == commitment_data.ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(404, "Support ticket not found.")

    if ticket.customer_id != customer.id:
        raise HTTPException(
            400,
            "The ticket does not belong to this customer."
        )

    if commitment_data.refund_id is not None:
        refund = db.query(Refund).filter(
            Refund.id == commitment_data.refund_id
        ).first()

        if refund is None:
            raise HTTPException(404, "Refund not found.")

        if refund.customer_id != customer.id:
            raise HTTPException(
                400,
                "The refund does not belong to this customer."
            )

    commitment = Commitment(**commitment_data.model_dump())
    db.add(commitment)

    try:
        db.flush()

        db.add(AuditRecord(
            entity_type="commitment",
            entity_id=commitment.id,
            action="commitment_created",
            description="New customer support commitment created.",
            actor="PromiseKeeper System",
        ))

        db.commit()
        db.refresh(commitment)
        return commitment

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Could not create the commitment."
        )


@router.get("/", response_model=list[CommitmentResponse])
def get_commitments(db: Session = Depends(get_db)):
    return db.query(Commitment).order_by(Commitment.id).all()


@router.get("/{commitment_id}", response_model=CommitmentResponse)
def get_commitment(
    commitment_id: int,
    db: Session = Depends(get_db)
):
    commitment = db.query(Commitment).filter(
        Commitment.id == commitment_id
    ).first()

    if commitment is None:
        raise HTTPException(404, "Commitment not found.")

    return commitment


@router.put("/{commitment_id}", response_model=CommitmentResponse)
def update_commitment(
    commitment_id: int,
    commitment_data: CommitmentUpdate,
    db: Session = Depends(get_db)
):
    commitment = db.query(Commitment).filter(
        Commitment.id == commitment_id
    ).first()

    if commitment is None:
        raise HTTPException(404, "Commitment not found.")

    update_data = commitment_data.model_dump(exclude_unset=True)

    customer_id = update_data.get(
        "customer_id", commitment.customer_id
    )
    ticket_id = update_data.get(
        "ticket_id", commitment.ticket_id
    )
    refund_id = update_data.get(
        "refund_id", commitment.refund_id
    )

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(404, "Customer not found.")

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(404, "Support ticket not found.")

    if ticket.customer_id != customer_id:
        raise HTTPException(
            400,
            "The ticket does not belong to this customer."
        )

    if refund_id is not None:
        refund = db.query(Refund).filter(
            Refund.id == refund_id
        ).first()

        if refund is None:
            raise HTTPException(404, "Refund not found.")

        if refund.customer_id != customer_id:
            raise HTTPException(
                400,
                "The refund does not belong to this customer."
            )

    for key, value in update_data.items():
        setattr(commitment, key, value)

    try:
        db.add(AuditRecord(
            entity_type="commitment",
            entity_id=commitment.id,
            action="commitment_updated",
            description="Customer support commitment updated.",
            actor="PromiseKeeper System",
        ))

        db.commit()
        db.refresh(commitment)
        return commitment

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Could not update the commitment."
        )


@router.post(
    "/{commitment_id}/verify",
    response_model=CommitmentResponse
)
def verify_commitment(
    commitment_id: int,
    db: Session = Depends(get_db)
):
    commitment = db.query(Commitment).filter(
        Commitment.id == commitment_id
    ).first()

    if commitment is None:
        raise HTTPException(404, "Commitment not found.")

    now = datetime.now(timezone.utc)

    if commitment.refund_id is not None:
        refund = db.query(Refund).filter(
            Refund.id == commitment.refund_id
        ).first()

        if refund is None:
            commitment.verification_status = "unverified"
            commitment.status = "pending"
            commitment.verification_details = (
                "Refund record not found. "
                "Fulfillment cannot be verified."
            )

        elif (
            refund.status.lower() == "completed"
            and refund.completed_at is not None
        ):
            commitment.verification_status = "verified"
            commitment.status = "completed"
            commitment.verification_details = (
                f"Verified using refund record #{refund.id}. "
                "Refund completion timestamp exists."
            )

            if commitment.completed_at is None:
                commitment.completed_at = refund.completed_at

        else:
            due_date = commitment.due_date

            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=timezone.utc)

            if now > due_date:
                commitment.verification_status = "failed"
                commitment.status = "failed"
                commitment.verification_details = (
                    f"Deadline passed. Refund #{refund.id} "
                    f"currently has status '{refund.status}'. "
                    "No completed refund evidence exists."
                )
            else:
                commitment.verification_status = "unverified"
                commitment.status = "pending"
                commitment.verification_details = (
                    f"Refund #{refund.id} is currently "
                    f"'{refund.status}'. Waiting for confirmed completion."
                )

    else:
        due_date = commitment.due_date

        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)

        if now > due_date:
            commitment.verification_status = "failed"
            commitment.status = "failed"
            commitment.verification_details = (
                "Deadline passed without linked business evidence."
            )
        else:
            commitment.verification_status = "unverified"
            commitment.status = "pending"
            commitment.verification_details = (
                "No linked business record is available. "
                "Manual verification is required."
            )

    try:
        db.add(AuditRecord(
            entity_type="commitment",
            entity_id=commitment.id,
            action="commitment_verification",
            description=commitment.verification_details,
            actor="PromiseKeeper System",
            details={
                "commitment_status": commitment.status,
                "verification_status": commitment.verification_status,
                "refund_id": commitment.refund_id,
            }
        ))

        db.commit()
        db.refresh(commitment)
        return commitment

    except Exception:
        db.rollback()
        logger.exception("Commitment verification failed")

        raise HTTPException(
            500,
            "Could not verify the commitment."
        )
