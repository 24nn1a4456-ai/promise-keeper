
from sqlalchemy.orm import Session

from app.models import (
    Customer,
    Order,
    Refund,
    Ticket,
    Commitment,
)


def get_customer_context(
    customer_id: int,
    db: Session
) -> str:

    # 1. Retrieve customer
    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id)
        .first()
    )

    if customer is None:
        raise ValueError("Customer not found")

    context = []

    context.append("VERIFIED CUSTOMER INFORMATION")
    context.append(f"Customer ID: {customer.id}")
    context.append(f"Customer Name: {customer.name}")
    context.append(f"Email: {customer.email}")

    if customer.phone:
        context.append(f"Phone: {customer.phone}")

    # 2. Retrieve customer orders
    orders = (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .order_by(Order.id.desc())
        .all()
    )

    context.append("\nCUSTOMER ORDERS")

    if not orders:
        context.append("No orders found.")

    for order in orders:
        context.append(
            f"""
Order ID: {order.id}
Order Number: {order.order_number}
Product: {order.product_name}
Amount: {order.amount}
Delivery Status: {order.delivery_status}
Tracking Number: {order.tracking_number or "Not available"}
"""
        )

    # 3. Retrieve customer refunds
    refunds = (
        db.query(Refund)
        .filter(Refund.customer_id == customer_id)
        .order_by(Refund.id.desc())
        .all()
    )

    context.append("\nCUSTOMER REFUNDS")

    if not refunds:
        context.append("No refunds found.")

    for refund in refunds:
        context.append(
            f"""
Refund ID: {refund.id}
Order ID: {refund.order_id}
Amount: {refund.amount}
Reason: {refund.reason}
Status: {refund.status}
Initiated At: {refund.initiated_at}
Completed At: {refund.completed_at or "Not completed"}
Transaction Reference: {refund.transaction_reference or "Not available"}
"""
        )

    # 4. Retrieve customer tickets
    tickets = (
        db.query(Ticket)
        .filter(Ticket.customer_id == customer_id)
        .order_by(Ticket.id.desc())
        .all()
    )

    context.append("\nCUSTOMER SUPPORT TICKETS")

    if not tickets:
        context.append("No support tickets found.")

    for ticket in tickets:
        context.append(
            f"""
Ticket ID: {ticket.id}
Order ID: {ticket.order_id}
Issue: {ticket.issue_description}
Priority: {ticket.priority}
Status: {ticket.status}
"""
        )

    # 5. Retrieve customer commitments
    commitments = (
        db.query(Commitment)
        .filter(Commitment.customer_id == customer_id)
        .order_by(Commitment.id.desc())
        .all()
    )

    context.append("\nCUSTOMER COMMITMENTS")

    if not commitments:
        context.append("No commitments found.")

    for commitment in commitments:
        context.append(
            f"""
Commitment ID: {commitment.id}
Ticket ID: {commitment.ticket_id}
Refund ID: {commitment.refund_id}
Promise: {commitment.promise_description}
Responsible Person: {commitment.responsible_person or "Not specified"}
Responsible Department: {commitment.responsible_department or "Not specified"}
Due Date: {commitment.due_date}
Status: {commitment.status}
Verification Status: {commitment.verification_status}
Verification Details: {commitment.verification_details or "Not available"}
Completed At: {commitment.completed_at or "Not completed"}
"""
        )

    return "\n".join(context)
