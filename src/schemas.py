from pydantic import BaseModel, Field, validator, EmailStr, constr, conint, conlist, AnyHttpUrl, field_validator, \
  model_validator
from datetime import datetime
from decimal import Decimal
from typing import Optional, Annotated, Any,Self
from annotated_types import UpperCase


from .enums import ItemStatus, TransactionType, TransactionOperation, PurchaseStatus, TransformType
from .config import SKY_TYPE



class ItemsSchema:

  class CreateItem(BaseModel):
    sky: SKY_TYPE
    barcode: str | None = Field(None, max_length=128)
    status: ItemStatus
    brand: str | None = Field(None, max_length=64)
    names: str = Field(..., max_length=64)
    unit: str = Field(..., max_length=64)
    categories_uid: int = Field(..., ge=1)
    description: str | None = None

    @model_validator(mode="after")
    @classmethod
    def empty_str_to_none(cls, values: Self):
      for key, value in values.model_dump().items():
        if isinstance(value, str) and value.strip() == "":
            setattr(values, key, None)
      return values

  class GetItem(CreateItem):
    uid: int
    created_at: datetime

  class UpdateItem(BaseModel):
    sky: SKY_TYPE | None = None
    barcode: str | None = Field(None, max_length=128)
    status: ItemStatus | None = Field(None)
    brand: str | None = Field(None, max_length=64)
    names: str | None = Field(None, max_length=64)
    unit: str | None = Field(None, max_length=64)
    categories_uid: int | None = Field(..., ge=1)
    description: str | None = None

class InventorySchema:

  class CreateInventory(BaseModel):
    title: str = Field(..., max_length=64)
    locations: AnyHttpUrl | None = Field(None, max_length=256)

    @field_validator('locations', mode="after")
    @classmethod
    def url_to_str(cls, v: AnyHttpUrl):
      return str(v)

  class GetInventory(CreateInventory):
    uid: int
    is_active: bool = Field(True)
    created_at: datetime

  class UpdateInventory(BaseModel):
    title: str | None = Field(None, max_length=64)
    locations: AnyHttpUrl | None = Field(None, max_length=256)
    is_active: bool | None = Field(None)


class InventoryItemSchema:

  class CreateInventoryItem(BaseModel):
    inventory_uid : int = Field(..., ge=1)
    item_uid: int = Field(..., ge=1)
    quantity: Decimal = Field(...,ge=0, max_digits=11, decimal_places=2)

  class GetInventoryItem(CreateInventoryItem):
    uid: int
    created_at: datetime

  class UpdateInventoryItem(BaseModel):
    inventory_uid : int | None = Field(None, ge=1)
    item_uid: int | None = Field(None, ge=1)
    quantity: Decimal | None = Field(None,gt=0, max_digits=11, decimal_places=2)


class TransactionSchema:

  class CreateTransaction(BaseModel):
    title: str = Field(..., max_length=64)
    individual: str = Field(..., max_length=128)
    transaction_type: TransactionType
    transaction_datetime: datetime
    operation: TransactionOperation
    note: str | None = Field(None,)
    @model_validator(mode="after")
    @classmethod
    def empty_str_to_none(cls, values: Self):
      for key, value in values.model_dump().items():
        if isinstance(value, str) and value.strip() == "":
            setattr(values, key, None)
      return values


  class GetTransaction(CreateTransaction):
    uid: int
    created_at: datetime

  class UpdateTransaction(BaseModel):
    title: str | None = Field(None, max_length=64)
    individual: str | None = Field(None, max_length=128)
    transaction_type: TransactionType | None = Field(None,)
    transaction_datetime: datetime | None = Field(None,)
    operation: TransactionOperation | None = Field(None,)
    note: str | None = Field(None,)


class AssetMovementSchema:

  class CreateAssetMovement(BaseModel):
    transaction_uid: int = Field(..., ge=1)
    inventory_items_uid: int = Field(..., ge=1)
    quantity_move: Decimal = Field(...,gt=0, max_digits=11, decimal_places=2)
    #og_quantity: Decimal = Field(...,gt=0, max_digits=11, decimal_places=2)

  class GetAssetMovement(CreateAssetMovement):
    uid: int
    created_at: datetime
    og_quantity: Decimal

  class UpdateAssetMovement(BaseModel):
    quantity_move: Decimal | None= Field(None,gt=0, max_digits=11, decimal_places=2)
    og_quantity: Decimal | None = Field(None,gt=0, max_digits=11, decimal_places=2)


class CategorySchema:

  class CreateCategory(BaseModel):
    title: str = Field(..., max_length=64)
    description: str | None = Field(None,)

  class GetCategory(BaseModel):
    uid: int
    title: str
    description: str | None
    created_at: datetime

  class UpdateCategory(BaseModel):
    title: str | None = Field(None, max_length=64)
    description: str | None = Field(None,)


