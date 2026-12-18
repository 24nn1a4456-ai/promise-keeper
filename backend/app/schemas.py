
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, EmailStr


# ==========================================
# COMMON CONFIGURATION
# ==========================================

class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# 1. CUSTOMER SCHEMAS
# ==========================================

class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: Optional[str] = None


class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class CustomerResponse(ORMBase):
    id: int
    name: str
    email: str
    phone: Optional[str]
    created_at: datetime


# ==========================================
# 2. ORDER SCHEMAS
# ==========================================

class OrderCreate(BaseModel):
    order_number: str = Field(min_length=1, max_length=50)
    customer_id: int
    product_name: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(ge=0)
    delivery_status: str = "processing"
    tracking_number: Optional[str] = None


class OrderUpdate(BaseModel):
    delivery_status: Optional[str] = None
    tracking_number: Optional[str] = None


class OrderResponse(ORMBase):
    id: int
    order_number: str
    customer_id: int
    product_name: str
    amount: Decimal
    order_date: datetime
    delivery_status: str
    tracking_number: Optional[str]


# ==========================================
# 3. REFUND SCHEMAS
# ==========================================

class RefundCreate(BaseModel):
    order_id: int
    customer_id: int
    amount: Decimal = Field(gt=0)
    reason: str = Field(min_length=3)


class RefundUpdate(BaseModel):
    status: str
    transaction_reference: Optional[str] = None


class RefundResponse(ORMBase):
    id: int
    order_id: int
    customer_id: int
    amount: Decimal
    reason: str
    status: str
    initiated_at: datetime
    completed_at: Optional[datetime]
    transaction_reference: Optional[str]


# ==========================================
# 4. TICKET SCHEMAS
# ==========================================

class TicketCreate(BaseModel):
    customer_id: int
    order_id: Optional[int] = None
    issue_description: str = Field(min_length=5)
    priority: str = "medium"


class TicketUpdate(BaseModel):
    priority: Optional[str] = None
    status: Optional[str] = None


class TicketResponse(ORMBase):
    id: int
    customer_id: int
    order_id: Optional[int]
    issue_description: str
    priority: str
    status: str
    created_at: datetime
    updated_at: datetime


# ==========================================
# 5. COMMITMENT SCHEMAS
# ==========================================

class CommitmentCreate(BaseModel):
    customer_id: int
    ticket_id: int
    refund_id: Optional[int] = None
    promise_description: str = Field(min_length=5)
    responsible_person: Optional[str] = None
    responsible_department: Optional[str] = None
    due_date: datetime


class CommitmentUpdate(BaseModel):
    responsible_person: Optional[str] = None
    responsible_department: Optional[str] = None
    due_date: Optional[datetime] = None


class CommitmentResponse(ORMBase):
    id: int
    customer_id: int
    ticket_id: int
    refund_id: Optional[int]
    promise_description: str
    responsible_person: Optional[str]
    responsible_department: Optional[str]
    due_date: datetime
    status: str
    verification_status: str
    verification_details: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]


# ==========================================
# 6. RESOLUTION SCHEMAS
# ==========================================

class ResolutionCreate(BaseModel):
    ticket_id: int
    problem_category: str
    action_taken: str
    outcome: Optional[str] = None
    success: Optional[bool] = None
    lessons_learned: Optional[str] = None


class ResolutionResponse(ORMBase):
    id: int
    ticket_id: int
    problem_category: str
    action_taken: str
    outcome: Optional[str]
    success: Optional[bool]
    lessons_learned: Optional[str]
    created_at: datetime


# ==========================================
# 7. AUDIT SCHEMAS
# ==========================================

class AuditCreate(BaseModel):
    entity_type: str
    entity_id: int
    action: str
    description: Optional[str] = None
    actor: Optional[str] = None
    details: Optional[dict] = None


class AuditResponse(ORMBase):
    id: int
    entity_type: str
    entity_id: int
    action: str
    description: Optional[str]
    actor: Optional[str]
    details: Optional[dict]
    created_at: datetime
