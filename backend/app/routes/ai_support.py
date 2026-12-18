
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer, AuditRecord

from app.services.customer_context_service import (
    get_customer_context
)

from app.services.support_ai_service import (
    generate_support_response
)

from app.services.hindsight_service import (
    retain_memory
)

router = APIRouter()
logger = logging.getLogger(__name__)


class AISupportRequest(BaseModel):
    customer_id: int = Field(gt=0)
    message: str = Field(min_length=1, max_length=5000)


class AISupportResponse(BaseModel):
    customer_id: int
    customer_name: str
    customer_message: str
    ai_response: str


@router.post("/support", response_model=AISupportResponse)
def ai_support(
    request: AISupportRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Verify customer
    customer = (
        db.query(Customer)
        .filter(Customer.id == request.customer_id)
        .first()
    )

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    try:
        # Step 2: Retrieve verified database context
        database_context = get_customer_context(
            customer_id=request.customer_id,
            db=db
        )

        # Step 3: Generate AI response
        response = generate_support_response(
            customer_id=request.customer_id,
            customer_message=request.message,
            database_context=database_context
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception("AI response generation failed")

        raise HTTPException(
            status_code=503,
            detail="AI support service is temporarily unavailable."
        )

    # Step 4: Save interaction to Hindsight
    try:
        memory_content = (
            f"Customer asked: {request.message}\n"
            f"PromiseKeeper AI responded: {response}"
        )

        retain_memory(
            customer_id=request.customer_id,
            content=memory_content,
            context=f"Customer support interaction for customer {request.customer_id}"
        )

        logger.info(
            "AI interaction retained for customer %s",
            request.customer_id
        )

    except Exception:
        logger.exception(
            "Hindsight retention failed for customer %s",
            request.customer_id
        )

    # Step 5: Create audit record in SQLite
    try:
        audit_record = AuditRecord(
            entity_type="customer",
            entity_id=customer.id,
            action="ai_support_interaction",
            description="AI support response generated",
            actor="PromiseKeeper AI",
            details={
                "customer_id": customer.id,
                "message_length": len(request.message),
                "response_generated": True,
                "memory_retention_attempted": True
            }
        )

        db.add(audit_record)
        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Audit logging failed for customer %s",
            customer.id
        )

    # Step 6: Return response
    return AISupportResponse(
        customer_id=customer.id,
        customer_name=customer.name,
        customer_message=request.message,
        ai_response=response
    )
