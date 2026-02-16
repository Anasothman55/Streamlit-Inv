from typing import Annotated, Type, TypeVar, TypeAlias
from pydantic import BaseModel, Field, AfterValidator
from sqlalchemy import Select, select
from sqlalchemy.ext.instrumentation import instrumentation_finders
from sqlalchemy.orm import Session
from sqlalchemy.orm.interfaces import ORMOption
from sqlalchemy.orm.attributes import InstrumentedAttribute

from .database import Base
from .enums import TransactionType, TransactionOperation

#! custom type
SKY_TYPE = Annotated[
  str,
  Field(max_length=256),
  AfterValidator(lambda v: v.upper()),
]

ModelType: TypeAlias = Type[Base]
ModelInstance = TypeVar("ModelInstance", bound=Base)
PydanticModelInstance = TypeVar("PydanticModelInstance", bound=BaseModel)

ModelColumn = InstrumentedAttribute

#? custom function





def get_all_stmt(page: int, limit: int, model: ModelType , *selection_load: ORMOption) -> Select:
  offset = (page - 1) * limit
  return  (
    select(
      model
    )
    .limit(limit)
    .offset(offset)
    .options(*selection_load)
  )

def update_model(model: ModelInstance, body: PydanticModelInstance, db: Session, raise_value: str) -> ModelInstance:
  if model:
    for key, value in body.model_dump(exclude_unset=True).items():
      setattr(model, key, value)
    try:
      db.commit()
      db.refresh(model)
      return model
    except Exception as e:
      db.rollback()
      raise e
  else:
    raise ValueError(raise_value)

def delete_model(model: ModelInstance, db: Session, raise_value: str) -> None:
  if model:
    try:
      db.delete(model)
      db.commit()
    except Exception as e:
      db.rollback()
      raise e
  else:
    raise ValueError(raise_value)





#* utils


def get_operation(types: TransactionType) -> TransactionOperation:
  inv_in = [
    TransactionType.PURCHASE,
    TransactionType.RETURN,
  ]

  inv_internal = [
    TransactionType.ADJUSTMENT,
    TransactionType.ASSEMBLY,
    TransactionType.DISASSEMBLY,
  ]

  if types in inv_in:
    return TransactionOperation.IN_
  elif types in inv_internal:
    return TransactionOperation.INTERNAL
  else:
    return TransactionOperation.OUT










