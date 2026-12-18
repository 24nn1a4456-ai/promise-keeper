
import logging

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Ticket, Customer, Order
from app.schemas import TicketCreate, TicketUpdate, TicketResponse

from app.services.hindsight_service import retain_memory

router = APIRouter()
logger = logging.getLogger(__name__)


def retain_ticket_memory(
    customer_id: int,
    ticket_id: int,
    issue_description: str,
    order_id: int = None
):
    """Store a support interaction in the customer's private memory bank."""

    try:
        content = (
            f"Customer support ticket #{ticket_id}. "
            f"Issue reported: {issue_description}. "
        )

        if order_id is not None:
            content += f"Related order ID: {order_id}."

        retain_memory(
            customer_id=customer_id,
            content=content,
            context=f"PromiseKeeper support ticket #{ticket_id}"
        )

        logger.info(
            "Hindsight memory retained for customer %s, ticket %s",
            customer_id,
            ticket_id
        )

    except Exception:
        logger.exception(
            "Hindsight retention failed for customer %s, ticket %s",
            customer_id,
            ticket_id
        )


@router.post(
    "/",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket_data: TicketCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == ticket_data.customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found."
        )

    if ticket_data.order_id is not None:
        order = db.query(Order).filter(
            Order.id == ticket_data.order_id
        ).first()

        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found."
            )

        if order.customer_id != customer.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The customer does not own this order."
            )

    ticket = Ticket(**ticket_data.model_dump())
    db.add(ticket)

    try:
        db.commit()
        db.refresh(ticket)

        # Save the interaction to Hindsight after the database commit.
        background_tasks.add_task(
            retain_ticket_memory,
            ticket.customer_id,
            ticket.id,
            ticket.issue_description,
            ticket.order_id
        )

        return ticket

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create the support ticket."
        )


@router.get("/", response_model=list[TicketResponse])
def get_tickets(db: Session = Depends(get_db)):
    return db.query(Ticket).order_by(Ticket.id).all()


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found."
        )

    return ticket


@router.put("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found."
        )

    update_data = ticket_data.model_dump(exclude_unset=True)

    if "customer_id" in update_data:
        customer = db.query(Customer).filter(
            Customer.id == update_data["customer_id"]
        ).first()

        if customer is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found."
            )

    if "order_id" in update_data and update_data["order_id"] is not None:
        order = db.query(Order).filter(
            Order.id == update_data["order_id"]
        ).first()

        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found."
            )

        resulting_customer_id = update_data.get(
            "customer_id", ticket.customer_id
        )

        if order.customer_id != resulting_customer_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The customer does not own this order."
            )

    elif "customer_id" in update_data and ticket.order_id is not None:
        order = db.query(Order).filter(
            Order.id == ticket.order_id
        ).first()

        if order and order.customer_id != update_data["customer_id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The new customer does not own the linked order."
            )

    for key, value in update_data.items():
        setattr(ticket, key, value)

    try:
        db.commit()
        db.refresh(ticket)
        return ticket

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not update the support ticket."
        )
