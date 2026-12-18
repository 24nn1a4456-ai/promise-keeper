
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Numeric,
    Boolean,
    JSON,
    Index,
    CheckConstraint,
)

from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


# ==========================================
# 1. CUSTOMERS
# ==========================================

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    phone = Column(String(20), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    orders = relationship(
        "Order",
        back_populates="customer"
    )

    refunds = relationship(
        "Refund",
        back_populates="customer"
    )

    tickets = relationship(
        "Ticket",
        back_populates="customer"
    )

    commitments = relationship(
        "Commitment",
        back_populates="customer"
    )


# ==========================================
# 2. ORDERS
# ==========================================

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    product_name = Column(String(200), nullable=False)

    amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    order_date = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    delivery_status = Column(
        String(50),
        default="processing",
        nullable=False
    )

    tracking_number = Column(
        String(100),
        nullable=True
    )

    customer = relationship(
        "Customer",
        back_populates="orders"
    )

    refunds = relationship(
        "Refund",
        back_populates="order"
    )

    tickets = relationship(
        "Ticket",
        back_populates="order"
    )

    __table_args__ = (
        CheckConstraint(
            "amount >= 0",
            name="check_order_amount_nonnegative"
        ),
    )


# ==========================================
# 3. REFUNDS
# ==========================================

class Refund(Base):
    __tablename__ = "refunds"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    reason = Column(Text, nullable=False)

    status = Column(
        String(50),
        default="pending",
        nullable=False
    )

    initiated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    transaction_reference = Column(
        String(150),
        nullable=True
    )

    order = relationship(
        "Order",
        back_populates="refunds"
    )

    customer = relationship(
        "Customer",
        back_populates="refunds"
    )

    commitments = relationship(
        "Commitment",
        back_populates="refund"
    )

    __table_args__ = (
        CheckConstraint(
            "amount >= 0",
            name="check_refund_amount_nonnegative"
        ),
    )


# ==========================================
# 4. SUPPORT TICKETS
# ==========================================

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=True
    )

    issue_description = Column(
        Text,
        nullable=False
    )

    priority = Column(
        String(30),
        default="medium",
        nullable=False
    )

    status = Column(
        String(50),
        default="open",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )

    customer = relationship(
        "Customer",
        back_populates="tickets"
    )

    order = relationship(
        "Order",
        back_populates="tickets"
    )

    commitments = relationship(
        "Commitment",
        back_populates="ticket"
    )

    resolutions = relationship(
        "ResolutionRecord",
        back_populates="ticket"
    )


# ==========================================
# 5. COMMITMENTS
# ==========================================

class Commitment(Base):
    __tablename__ = "commitments"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    ticket_id = Column(
        Integer,
        ForeignKey("tickets.id"),
        nullable=False
    )

    refund_id = Column(
        Integer,
        ForeignKey("refunds.id"),
        nullable=True
    )

    promise_description = Column(
        Text,
        nullable=False
    )

    responsible_person = Column(
        String(150),
        nullable=True
    )

    responsible_department = Column(
        String(100),
        nullable=True
    )

    due_date = Column(
        DateTime(timezone=True),
        nullable=False
    )

    status = Column(
        String(50),
        default="pending",
        nullable=False
    )

    verification_status = Column(
        String(50),
        default="unverified",
        nullable=False
    )

    verification_details = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    customer = relationship(
        "Customer",
        back_populates="commitments"
    )

    ticket = relationship(
        "Ticket",
        back_populates="commitments"
    )

    refund = relationship(
        "Refund",
        back_populates="commitments"
    )


# ==========================================
# 6. RESOLUTION RECORDS
# ==========================================

class ResolutionRecord(Base):
    __tablename__ = "resolution_records"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(
        Integer,
        ForeignKey("tickets.id"),
        nullable=False
    )

    problem_category = Column(
        String(150),
        nullable=False
    )

    action_taken = Column(
        Text,
        nullable=False
    )

    outcome = Column(
        Text,
        nullable=True
    )

    success = Column(
        Boolean,
        nullable=True
    )

    lessons_learned = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    ticket = relationship(
        "Ticket",
        back_populates="resolutions"
    )


# ==========================================
# 7. AUDIT RECORDS
# ==========================================

class AuditRecord(Base):
    __tablename__ = "audit_records"

    id = Column(Integer, primary_key=True, index=True)

    entity_type = Column(
        String(100),
        nullable=False
    )

    entity_id = Column(
        Integer,
        nullable=False
    )

    action = Column(
        String(100),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    actor = Column(
        String(150),
        nullable=True
    )

    details = Column(
        JSON,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )


# ==========================================
# DATABASE INDEXES
# ==========================================

Index(
    "ix_orders_customer_id",
    Order.customer_id
)

Index(
    "ix_refunds_order_id",
    Refund.order_id
)

Index(
    "ix_refunds_customer_id",
    Refund.customer_id
)

Index(
    "ix_tickets_customer_id",
    Ticket.customer_id
)

Index(
    "ix_commitments_customer_id",
    Commitment.customer_id
)

Index(
    "ix_commitments_due_date",
    Commitment.due_date
)

Index(
    "ix_commitments_status",
    Commitment.status
)

Index(
    "ix_audit_entity",
    AuditRecord.entity_type,
    AuditRecord.entity_id
)
