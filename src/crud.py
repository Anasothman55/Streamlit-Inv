from typing import Any, Type, List, Sequence, Literal

import streamlit as st
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, Select, func
from rich import print
from sqlalchemy.orm.interfaces import ORMOption
from decimal import Decimal

from .enums import TransactionOperation
from .config import get_all_stmt, update_model, delete_model
from .schemas import (
  CategorySchema,
  TransactionSchema,
  ItemsSchema,
  InventoryItemSchema,
  InventorySchema,
  AssetMovementSchema
)
from .models import (
  Category,
  Item,
  Transaction,
  AssetMovement,
  Inventory,
  InventoryItem
)
from .database import SessionLocal
from .config import ModelColumn

class ItemsCrud:

  def __init__(self, db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_one(self, field: str, value: Any, *selection_load: ORMOption) -> Item | None:
    stmt = select(Item).where(getattr(Item, field) == value).options(*selection_load)
    return self.db.execute(stmt).scalar_one_or_none()

  def get_count(self) -> int:
    return self.db.execute(select(func.count(Item.uid))).scalar()

  def get_all(self, *selection_load: ORMOption, page: int | None = None, limit: int | None = None)-> Sequence[Item]:
    stmt: Select = (
      select(Item)
      .options(*selection_load)
    )

    if limit:
      page = page if page else 1
      offset = (page - 1) * limit
      stmt = stmt.offset(offset).limit(limit)

    return self.db.execute(stmt).scalars().all()

  def create(self, body: ItemsSchema.CreateItem,) -> Item:
    item = Item(**body.model_dump())
    self.db.add(item)
    self.db.flush()
    return item

  def update(self, uid: int, body: ItemsSchema.UpdateItem) -> Item:
    item = self.get_one("uid", uid)
    if item:
      for key, value in body.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
      try:
        self.db.commit()
        self.db.refresh(item)
        return item
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Item not found")

  def delete(self, uid: int) -> None:
    item = self.get_one("uid", uid)
    if item:
      try:
        self.db.delete(item)
        self.db.commit()
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Item not found")


class InventoryCrud:

  def __init__(self,db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_one(self, field: str, value: Any) -> Inventory | None:
    stmt = select(Inventory).where(getattr(Inventory, field) == value)
    return self.db.execute(stmt).scalar_one_or_none()


  def get_all(self)-> Sequence[Inventory]:
    stmt = (
      select(
        Inventory
      )
    )
    return self.db.execute(stmt).scalars().all()


  def create(self, body: InventorySchema.CreateInventory) -> Inventory:
    print(body)
    inv = Inventory(**body.model_dump())
    try:
      self.db.add(inv)
      self.db.commit()
      self.db.refresh(inv)
      return inv
    except Exception as e:
      self.db.rollback()
      raise e


  def update(self, uid: int, body: InventorySchema.UpdateInventory) -> Inventory:
    inv = self.get_one("uid", uid)
    if inv:
      for key, value in body.model_dump(exclude_unset=True).items():
        setattr(inv, key, value)
      try:
        self.db.commit()
        self.db.refresh(inv)
        return inv
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Inventory not found")

  def delete(self, uid: int) -> None:
    inv = self.get_one("uid", uid)
    if inv:
      try:
        self.db.delete(inv)
        self.db.commit()
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Inventory not found")

class InventoryItemCrud:

  def __init__(self, db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_one(self, field: str, value: Any) -> InventoryItem | None:
    stmt = select(InventoryItem).where(getattr(InventoryItem, field) == value)
    return self.db.execute(stmt).scalar_one_or_none()


  def get_all(self, *selection_load: ORMOption, page: int | None = None, limit: int | None = None)-> Sequence[InventoryItem]:
    stmt: Select = (
      select(InventoryItem)
      .options(*selection_load)
    )

    if limit:
      page = page if page else 1
      offset = (page - 1) * limit
      stmt = stmt.offset(offset).limit(limit)

    return self.db.execute(stmt).scalars().all()


  def create(self, body: InventoryItemSchema.CreateInventoryItem) -> InventoryItem:
    inv_item = InventoryItem(**body.model_dump())
    self.db.add(inv_item)
    return inv_item


  def update(self, uid: int, body: InventoryItemSchema.UpdateInventoryItem) -> InventoryItem:
    inv_item = self.get_one("uid", uid)
    if inv_item:
      for key, value in body.model_dump(exclude_unset=True).items():
        setattr(inv_item, key, value)
      try:
        self.db.commit()
        self.db.refresh(inv_item)
        return inv_item
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Inventory_Item not found")

  def delete(self, uid: int) -> None:
    inv_item = self.get_one("uid", uid)
    if inv_item:
      try:
        self.db.delete(inv_item)
        self.db.commit()
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Inventory_Item not found")

class TransactionCrud:

  def __init__(self, db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_count(self) -> int:
    return self.db.execute(select(func.count(Transaction.uid))).scalar()

  def get_one(self, field: str, value: Any, selection_load: List[ORMOption]) -> Transaction | None:
    stmt = (
      select(Transaction)
      .where(getattr(Transaction, field) == value)
      .options(*selection_load)
    )
    return self.db.execute(stmt).scalar_one_or_none()

  def get_all(
      self,
      *selection_load: ORMOption,
      page: int | None = None,
      limit: int | None = None,
      orderby: ModelColumn | None = None,
      order: Literal["desc", "asc"] = "desc",
  )-> Sequence[Transaction]:
    stmt: Select = (
      select(Transaction)
      .options(*selection_load)
    )

    if orderby:
      stmt = stmt.order_by(orderby.desc() if order == "desc" else orderby.asc())

    if limit:
      page = page if page else 1
      offset = (page - 1) * limit
      stmt = stmt.offset(offset).limit(limit)

    return self.db.execute(stmt).scalars().all()

  def create(self, body: TransactionSchema.CreateTransaction) -> Transaction:
    transaction = Transaction(**body.model_dump())
    try:
      self.db.add(transaction)
      self.db.commit()
      self.db.refresh(transaction)
      return transaction
    except Exception as e:
      self.db.rollback()
      raise e

  def update(self, uid: int, body: TransactionSchema.UpdateTransaction) -> Transaction:
    transaction = self.get_one("uid", uid)
    if transaction:
      for key, value in body.model_dump(exclude_unset=True).items():
        setattr(transaction, key, value)
      try:
        self.db.commit()
        self.db.refresh(transaction)
        return transaction
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Transaction not found")

  def delete(self, uid: int) -> None:
    transaction = self.get_one("uid", uid)
    if transaction:
      try:
        self.db.delete(transaction)
        self.db.commit()
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Transaction not found")


class AssetMovementCrud:

  def __init__(self, db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_count(self) -> int:
    return self.db.execute(select(func.count(AssetMovement.uid))).scalar()

  def get_one(self, field: str, value: Any, *selection_load: ORMOption) -> AssetMovement | None:
    stmt = (
      select(AssetMovement)
      .where(getattr(AssetMovement, field) == value)
      .options(*selection_load)
    )
    return self.db.execute(stmt).scalar_one_or_none()


  def get_all(self,*selection_load: ORMOption, page: int, limit: int)-> Sequence[AssetMovement]:
    stmt = get_all_stmt(page, limit, AssetMovement, *selection_load)
    return self.db.execute(stmt).scalars().all()

  def create(self, body: AssetMovementSchema.CreateAssetMovement, operation: TransactionOperation) -> tuple[AssetMovement,Decimal]:

    inv_item: InventoryItem | None = self.db.execute(select(InventoryItem)
      .where(InventoryItem.uid == body.inventory_items_uid)
      .with_for_update()
    ).scalar_one_or_none()

    if not inv_item:
      st.error("Inventory item not found")
      st.stop()

    if operation == TransactionOperation.OUT:
      if body.quantity_move > Decimal(str(inv_item.quantity)):
        st.error("Must be more than current inventory quantity")
        st.stop()


    og_quantity = inv_item.quantity
    if operation == TransactionOperation.OUT:
      new_quantity = Decimal(str(og_quantity)) - body.quantity_move
    elif operation == TransactionOperation.IN_:
      new_quantity = Decimal(str(og_quantity)) + body.quantity_move

    model = AssetMovement(**body.model_dump(),og_quantity=og_quantity)

    self.db.add(model)
    inv_item.quantity = float(new_quantity)
    return model, new_quantity


  def update(self, uid: int, body: AssetMovementSchema.UpdateAssetMovement) -> AssetMovement:
    model = self.get_one("uid", uid)
    return update_model(model, body, self.db, "Asset Movement not found")


  def delete(self, uid: int) -> None:
    model = self.get_one("uid", uid)
    delete_model(model, self.db, "Asset Movement not found")


class CategoriesCrud:

  def __init__(self, db: Session | None = None):
    self.db: Session = db if db else SessionLocal()

  def __enter__(self):
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.db.close()

  def get_one(self, field: str, value: Any) -> Category | None:
    stmt = select(Category).where(getattr(Category, field) == value)
    return self.db.execute(stmt).scalar_one_or_none()

  def get_all(self)-> list[tuple[Category, int]]:
    stmt = (
      select(
        Category,
        func.count(Item.uid).label("item_count")
      )
      .outerjoin(Item)
      .group_by(Category.uid, Category.title, Category.description, Category.created_at)
    )
    return self.db.execute(stmt).all()

  def create(self, body: CategorySchema.CreateCategory) -> Category:
    category = Category(**body.model_dump())
    try:
      self.db.add(category)
      self.db.commit()
      self.db.refresh(category)
      return category
    except Exception as e:
      self.db.rollback()
      raise e

  def update(self, uid: int, body: CategorySchema.UpdateCategory) -> Category:
    category = self.get_one("uid", uid)
    if category:
      for key, value in body.model_dump(exclude_unset=True).items():
        setattr(category, key, value)
      try:
        self.db.commit()
        self.db.refresh(category)
        return category
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Category not found")

  def delete(self, uid: int) -> None:
    category = self.get_one("uid", uid)
    if category:
      try:
        self.db.delete(category)
        self.db.commit()
      except Exception as e:
        self.db.rollback()
        raise e
    else:
      raise ValueError("Category not found")








