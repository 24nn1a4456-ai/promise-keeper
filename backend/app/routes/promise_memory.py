from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.promise_db import get_customer_promises
from app.services.promise_hindsight_service import (
    retain_promise_memory,
    recall_promise_memory,
    reflect_promise_memory,
)

router = APIRouter()


class MemoryRequest(BaseModel):
    content: str
    customer_id: str
    context: str = "Customer interaction"


@router.post("/memory/retain")
def store_memory(request: MemoryRequest):
    """Store a customer memory record in Hindsight."""
    try:
        retain_promise_memory(
            content=request.content,
            customer_id=request.customer_id,
            context=request.context
        )

        return {
            "success": True,
            "message": "Memory stored successfully!",
            "customer_id": request.customer_id
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/memory/recall")
def get_memory(query: str, customer_id: str):
    """Retrieve stored Hindsight memories for a customer."""
    try:
        results = recall_promise_memory(
            query=query,
            customer_id=customer_id
        )

        memories = [
            memory.text
            for memory in results.results
        ]

        return {
            "success": True,
            "customer_id": customer_id,
            "memories": memories
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/memory/reflect")
def get_reflection(query: str, customer_id: str):
    """Reflect on customer memories anchored with verified SQLite promise records."""
    try:
        promises = get_customer_promises(customer_id)

        verified_promises = [
            {
                "order_id": promise["order_id"],
                "description": promise["promise_description"],
                "deadline": promise["promised_by"],
                "current_status": promise["status"],
                "status_updated_at": promise["status_updated_at"]
            }
            for promise in promises
        ]

        enhanced_query = f"""
        Analyze the following customer memories.

        Customer ID: {customer_id}

        User's question:
        {query}

        Verified current promise records from SQLite:
        {verified_promises}

        Important accuracy rules:
        1. Treat SQLite records as the authoritative source
           for current promise statuses and deadlines.
        2. A status of Fulfilled does not prove the promise
           was completed on time.
        3. If status_updated_at is missing, do not invent
           a fulfillment date.
        4. Clearly distinguish historical memories from
           current verified records.
        5. Do not claim that an action has been performed
           when it is only a recommendation.
        6. Present recommended improvements as suggestions.
        """

        result = reflect_promise_memory(
            query=enhanced_query,
            customer_id=customer_id
        )

        return {
            "success": True,
            "customer_id": customer_id,
            "verified_promises": verified_promises,
            "reflection": result.text
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
