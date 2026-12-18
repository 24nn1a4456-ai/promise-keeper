
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Refund, Order, Customer
from app.schemas import RefundCreate, RefundUpdate, RefundResponse

router = APIRouter()


@router.post("/", response_model=RefundResponse, status_code=status.HTTP_201_CREATED)
def create_refund(refund_data: RefundCreate, db: Session = Depends(get_db)):
    order = db.query(Order).filter(
        Order.id == refund_data.order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found."
        )

    customer = db.query(Customer).filter(
        Customer.id == refund_data.customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found."
        )

    if order.customer_id != customer.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The customer does not own this order."
        )

    refund = Refund(**refund_data.model_dump())
    db.add(refund)

    try:
        db.commit()
        db.refresh(refund)
        return refund
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create this refund due to a database conflict."
        )


@router.get("/", response_model=list[RefundResponse])
def get_refunds(db: Session = Depends(get_db)):
    return db.query(Refund).order_by(Refund.id).all()


@router.get("/{refund_id}", response_model=RefundResponse)
def get_refund(refund_id: int, db: Session = Depends(get_db)):
    refund = db.query(Refund).filter(
        Refund.id == refund_id
    ).first()

    if refund is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found."
        )

    return refund


@router.put("/{refund_id}", response_model=RefundResponse)
def update_refund(
    refund_id: int,
    refund_data: RefundUpdate,
    db: Session = Depends(get_db)
):
    refund = db.query(Refund).filter(
        Refund.id == refund_id
    ).first()

    if refund is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found."
        )

    update_data = refund_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(refund, key, value)

    try:
        db.commit()
        db.refresh(refund)
        return refund
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not update this refund."
        )
