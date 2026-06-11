from pydantic import BaseModel, Field, UUID4
from typing import Optional, Any
from datetime import date, datetime
from decimal import Decimal


class DepartmentSchema(BaseModel):
    id: int
    code: str
    name: str

    model_config = {"from_attributes": True}


class SppNodeSchema(BaseModel):
    id: int
    business_key: str
    parent_business_key: Optional[str]
    code: str
    name: str
    level: int
    is_active: bool
    valid_from: date
    valid_to: Optional[date]
    departments: list[DepartmentSchema] = []

    model_config = {"from_attributes": True}


class SppTreeNodeSchema(BaseModel):
    """Узел дерева с вложенными детьми — для отдачи во фронт."""
    id: int
    business_key: str
    code: str
    name: str
    level: int
    is_active: bool
    departments: list[DepartmentSchema] = []
    children: list["SppTreeNodeSchema"] = []
    amount: Optional[Decimal] = None

    model_config = {"from_attributes": True}


SppTreeNodeSchema.model_rebuild()


class AvailableDatesResponse(BaseModel):
    dates: list[date]


class TreeResponse(BaseModel):
    date: date
    nodes: list[SppTreeNodeSchema]


class DistributeRequest(BaseModel):
    selected_ids: list[int] = Field(..., min_length=1)
    total_amount: Decimal = Field(..., gt=0)
    spp_date: date
    session_id: str


class DistributeResponse(BaseModel):
    redis_key: str
    nodes: list[SppTreeNodeSchema]
    total_amount: Decimal


class SaveCalculationRequest(BaseModel):
    redis_key: str
    session_id: str


class CalculationResultSchema(BaseModel):
    id: UUID4
    session_id: str
    total_amount: Decimal
    spp_valid_date: date
    status: str
    created_at: datetime
    snapshot: dict[str, Any]

    model_config = {"from_attributes": True}


class SavedListResponse(BaseModel):
    items: list[CalculationResultSchema]
