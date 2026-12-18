from datetime import date

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.promise_db import (
    add_promise,
    get_customer_promises,
    update_promise_status,
    get_promise_by_id,
    get_promise_history,
)
from app.services.promise_hindsight_service import (
    retain_promise_memory,
    reflect_promise_memory,
)

router = APIRouter()


class PromiseRequest(BaseModel):
    customer_id: str
    order_id: str
    promise_description: str
    promised_by: str


class PromiseStatusRequest(BaseModel):
    promise_id: int
    status: str


class CustomerMessageRequest(BaseModel):
    customer_id: str
    message: str


@router.post("/promise/track")
def track_promise(request: PromiseRequest):
    """Store a customer promise in SQLite and retain it in Hindsight memory."""
    try:
        date.fromisoformat(request.promised_by)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="promised_by must be a valid ISO date (YYYY-MM-DD)."
        )

    try:
        promise_content = (
            f"Support agent promised {request.promise_description} "
            f"for order {request.order_id} "
            f"by {request.promised_by}."
        )
        promise_id = add_promise(
            customer_id=request.customer_id,
            order_id=request.order_id,
            description=request.promise_description,
            promised_by=request.promised_by
        )

        retain_promise_memory(
            content=promise_content,
            customer_id=request.customer_id,
            context="Support promise tracking"
        )

        return {
            "success": True,
            "message": "Customer promise stored successfully!",
            "promise_id": promise_id,
            "customer_id": request.customer_id,
            "order_id": request.order_id,
            "promised_by": request.promised_by
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/promise/check")
def check_promises(customer_id: str):
    """Split a customer's pending promises into overdue and upcoming lists."""
    try:
        promises = get_customer_promises(customer_id)
        today = date.today()

        overdue_promises = []
        upcoming_promises = []

        for promise in promises:
            promise_date = date.fromisoformat(promise["promised_by"])

            if promise["status"] != "Pending":
                continue

            if promise_date < today:
                overdue_promises.append(promise)
            else:
                upcoming_promises.append(promise)

        return {
            "success": True,
            "customer_id": customer_id,
            "checked_on": today.isoformat(),
            "overdue_count": len(overdue_promises),
            "upcoming_count": len(upcoming_promises),
            "overdue_promises": overdue_promises,
            "upcoming_promises": upcoming_promises
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.put("/promise/status")
def change_promise_status(request: PromiseStatusRequest):
    """Update a promise status and record outcome learning in Hindsight."""
    try:
        allowed_statuses = ["Pending", "Fulfilled", "Missed"]

        if request.status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Status must be Pending, Fulfilled, or Missed."
            )

        promise = get_promise_by_id(request.promise_id)

        if promise is None:
            raise HTTPException(
                status_code=404,
                detail="Promise not found."
            )

        if promise["status"] == request.status:
            return {
                "success": True,
                "message": "Promise already has this status. No duplicate memory created.",
                "promise_id": request.promise_id,
                "customer_id": promise["customer_id"],
                "status": request.status
            }

        updated = update_promise_status(
            promise_id=request.promise_id,
            status=request.status
        )

        if updated == 0:
            raise HTTPException(
                status_code=404,
                detail="Promise not found."
            )

        retain_promise_memory(
            content=(
                f"The promise to {promise['promise_description']} "
                f"for order {promise['order_id']} "
                f"for customer {promise['customer_id']} "
                f"was marked as {request.status}. "
                f"The original deadline was {promise['promised_by']}."
            ),
            customer_id=promise["customer_id"],
            context="Promise outcome learning"
        )

        return {
            "success": True,
            "message": "Promise status updated and outcome saved in Hindsight!",
            "promise_id": request.promise_id,
            "customer_id": promise["customer_id"],
            "order_id": promise["order_id"],
            "status": request.status
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/promise/history")
def promise_history(customer_id: str):
    """Return full promise history for a customer."""
    try:
        promises = get_promise_history(customer_id)

        return {
            "success": True,
            "customer_id": customer_id,
            "total_promises": len(promises),
            "promises": promises
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/customer/insights")
def customer_insights(customer_id: str):
    """Return verified promise summary and recurring customer learning insights."""
    try:
        promises = get_promise_history(customer_id)
        verified_promise_summary = [
            {
                "order_id": promise["order_id"],
                "description": promise["promise_description"],
                "deadline": promise["promised_by"],
                "status": promise["status"],
                "verified_status_timestamp": promise["status_updated_at"]
            }
            for promise in promises
        ]

        reflection = reflect_promise_memory(
            query=(
                "Analyze only recurring customer concerns and general support patterns. "
                "Suggest useful future support actions. Do not report individual order "
                "statuses, exact dates, deadlines, or fulfillment timestamps. "
                "Those verified facts are provided separately from the structured "
                "promise history."
            ),
            customer_id=customer_id
        )

        return {
            "success": True,
            "customer_id": customer_id,
            "total_promises": len(promises),
            "promise_history": promises,
            "verified_promise_summary": verified_promise_summary,
            "learning_insights": reflection.text
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/customer/personalized-response")
def personalized_response(request: CustomerMessageRequest):
    """Retain the customer's message and draft a grounded personalized reply."""
    try:
        promises = get_customer_promises(request.customer_id)

        verified_promises = [
            {
                "order_id": promise["order_id"],
                "description": promise["promise_description"],
                "deadline": promise["promised_by"],
                "current_status": promise["status"]
            }
            for promise in promises
        ]

        retain_promise_memory(
            content=(
                f"Customer {request.customer_id} explicitly said: "
                f"{request.message}. "
                "Store this as a customer interaction. "
                "Do not infer or add an order issue, refund delay, "
                "complaint, or preference unless the customer explicitly "
                "mentioned it."
            ),
            customer_id=request.customer_id,
            context="Customer's actual message"
        )

        reflection = reflect_promise_memory(
            query=(
                f"The customer has sent this latest message: "
                f"{request.message}\n\n"
                f"Verified current promise records from SQLite: "
                f"{verified_promises}\n\n"
                "Use previous customer experiences and communication "
                "preferences to draft a helpful, empathetic response. "
                "Use only the verified current statuses and deadlines "
                "provided above. Never claim that an employee has checked, processed, "
                "prioritized, monitored, or scheduled anything unless "
                "the system confirms that action. Present suggested actions "
                "as recommendations, not completed actions. "
                "Do not promise future updates, processing times, or resolution "
                "unless an actual follow-up action or deadline is recorded. "
                "Use wording such as 'The support team should verify this and "
                "provide an update' instead. "
                "If no matching record exists, say that the status needs "
                "to be checked. Do not assume a promise was fulfilled on time just because "
                "its current status is Fulfilled. Only state that it was "
                "completed on time if a verified fulfillment timestamp "
                "proves it. Otherwise, simply say it is marked Fulfilled."
            ),
            customer_id=request.customer_id
        )

        return {
            "success": True,
            "customer_id": request.customer_id,
            "customer_message": request.message,
            "verified_promises": verified_promises,
            "personalized_response": reflection.text
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
