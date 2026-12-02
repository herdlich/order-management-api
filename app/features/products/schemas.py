from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SchemaBase(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
    )


class ProductCreate(BaseModel):
    product_name: str
    product_cost: Decimal = Field(gt=0, description="The cost must be greater than zero")


class ProductUpdate(SchemaBase):
    product_name: str | None = Field(default=None, min_length=3)
    product_cost: Decimal | None = Field(gt=0, default=None)
    quantity: int | None = Field(default=None, ge=0)


class ProductResponse(SchemaBase):
    product_id: int
    product_name: str
    product_cost: Decimal
    quantity: int
    status: str
    created_at: datetime


class ProductFilters(BaseModel):
    search: str | None = Field(default=None, max_length=100)
    min_price: Decimal | None = Field(default=None, gt=0)
    max_price: Decimal | None = Field(default=None, gt=0)
    page: int = Field(default=1, ge=1)
    sort: Literal["id", "price_asc", "price_desc"] = "id"
