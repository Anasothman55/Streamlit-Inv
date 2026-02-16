from typing import List

from .database import Base, engine, text
from datetime import datetime
from sqlalchemy import (
    String, Integer, BigInteger, Boolean, Text,
    ForeignKey, Numeric, Enum, Date, DateTime, UniqueConstraint, Sequence
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .enums import ItemStatus, TransactionType, TransactionOperation, PurchaseStatus, TransformType

class TimestampMixin:
  created_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    server_default=func.now(),
    nullable=False,
  )


class Category(TimestampMixin, Base):
  __tablename__ = "category"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  title: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
  description: Mapped[str | None] = mapped_column(Text)

  Item: Mapped[List[Item]] = relationship(
      "Item",
    back_populates="Category",
    lazy="select",
  )

class Inventory(TimestampMixin, Base):
  __tablename__ = "inventory"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  title: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
  locations: Mapped[str | None] = mapped_column(String(256))
  is_active: Mapped[bool] = mapped_column(Boolean, default=True)

  InventoryItem: Mapped[InventoryItem | None] = relationship(
    "InventoryItem",
    back_populates="Inventory",
    lazy="select"
  )

class Item(TimestampMixin, Base):
  __tablename__ = "items"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  sky: Mapped[str] = mapped_column(String(256), unique=True, nullable=False)
  barcode: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)

  status: Mapped[ItemStatus] = mapped_column(
      Enum(ItemStatus, native_enum=False),
      default=ItemStatus.ACTIVE,
      nullable=False,
  )

  description: Mapped[str | None] = mapped_column(Text)
  brand: Mapped[str | None] = mapped_column(String(64))
  names: Mapped[str] = mapped_column(String(64))
  unit: Mapped[str] = mapped_column(String(64))

  categories_uid: Mapped[int | None] = mapped_column(
      ForeignKey("category.uid", ondelete="SET NULL"),
      nullable=True,
  )

  Category: Mapped[Category | None] = relationship(
      "Category",
      back_populates="Item",
      lazy="select",
  )

  InventoryItem: Mapped[List[InventoryItem] | None] = relationship(
    "InventoryItem",
    back_populates="Item",
    lazy="select"
  )

class InventoryItem(TimestampMixin, Base):
  __tablename__ = "inventory_items"
  __table_args__ = (
      UniqueConstraint("inventory_uid", "item_uid"),
  )

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  inventory_uid: Mapped[int] = mapped_column(ForeignKey("inventory.uid", ondelete="RESTRICT"), nullable=False)
  item_uid: Mapped[int] = mapped_column(ForeignKey("items.uid", ondelete="RESTRICT"), nullable=False)
  quantity: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

  Item: Mapped[Item] = relationship(
    "Item",
    back_populates="InventoryItem",
    lazy='select'
  )

  Inventory: Mapped[Inventory] = relationship(
    "Inventory",
    back_populates="InventoryItem",
    lazy='select'
  )

  AssetMovement: Mapped[List[AssetMovement] | None] = relationship(
    "AssetMovement",
    back_populates="InventoryItem",
    lazy="select"
  )


transaction_invoice_seq = Sequence(
    "transaction_invoice_seq",
    metadata=Base.metadata,
)
class Transaction(TimestampMixin, Base):
  __tablename__ = "transactions"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  title: Mapped[str] = mapped_column(String(64), nullable=False)
  individual: Mapped[str] = mapped_column(String(128), nullable=False)
  transaction_type: Mapped[TransactionType] = mapped_column(
      Enum(TransactionType, native_enum=False),
      nullable=False,
  )

  transaction_datetime: Mapped[datetime] = mapped_column(
      DateTime, server_default=func.now()
  )

  invoice_number: Mapped[int] = mapped_column(
    Integer,
    transaction_invoice_seq,
    server_default=transaction_invoice_seq.next_value(),
    nullable=False,
    unique=True,
    index=True,
  )

  operation: Mapped[TransactionOperation | None] = mapped_column(
      Enum(TransactionOperation, native_enum=False)
  )

  note: Mapped[str | None] = mapped_column(Text)

  AssetMovement: Mapped[List[AssetMovement]] = relationship(
    "AssetMovement",
    back_populates="Transaction",
    lazy="select",
  )

class AssetMovement(TimestampMixin, Base):
  __tablename__ = "asset_movements"
  __table_args__ = (
      UniqueConstraint("transaction_uid", "inventory_items_uid"),
  )

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  transaction_uid: Mapped[int] = mapped_column(
      ForeignKey("transactions.uid", ondelete="CASCADE")
  )
  inventory_items_uid: Mapped[int | None] = mapped_column(
      ForeignKey("inventory_items.uid", ondelete="SET NULL")
  )
  quantity_move: Mapped[float] = mapped_column(Numeric(11, 2))
  og_quantity: Mapped[float] = mapped_column(Numeric(11, 2))

  Transaction: Mapped[Transaction] = relationship(
    "Transaction",
    back_populates="AssetMovement",
    lazy="select",
  )

  InventoryItem: Mapped[InventoryItem | None] = relationship(
    "InventoryItem",
    back_populates="AssetMovement",
    lazy="select"
  )

  Item: Mapped[Item | None] = relationship(
    "Item",
    secondary="inventory_items",
    primaryjoin="AssetMovement.inventory_items_uid==InventoryItem.uid",
    secondaryjoin="InventoryItem.item_uid==Item.uid",
    viewonly=True,
    lazy="select"
  )

  Inventory: Mapped[Inventory | None] = relationship(
    "Inventory",
    secondary="inventory_items",
    primaryjoin="AssetMovement.inventory_items_uid==InventoryItem.uid",
    secondaryjoin="InventoryItem.inventory_uid==Inventory.uid",
    viewonly=True,
    lazy="select"
  )

class InventoryTransfer(TimestampMixin, Base):
    __tablename__ = "inventory_transfer"

    uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    transaction_uid: Mapped[int] = mapped_column(
        ForeignKey("transactions.uid", ondelete="CASCADE")
    )
    from_inventory_uid: Mapped[int | None] = mapped_column(
        ForeignKey("inventory.uid", ondelete="SET NULL")
    )
    to_inventory_uid: Mapped[int | None] = mapped_column(
        ForeignKey("inventory.uid", ondelete="SET NULL")
    )
    inventory_items_uid: Mapped[int | None] = mapped_column(
        ForeignKey("inventory_items.uid", ondelete="SET NULL")
    )
    quantity_move: Mapped[float] = mapped_column(Numeric(11, 2))
    og_quantity: Mapped[float] = mapped_column(Numeric(11, 2))
    note: Mapped[str | None] = mapped_column(Text)


class Purchase(TimestampMixin, Base):
  __tablename__ = "purchases"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  transaction_uid: Mapped[int] = mapped_column(ForeignKey("transactions.uid"))

  invoice_number: Mapped[int]
  supplier_name: Mapped[str] = mapped_column(String(128))

  status: Mapped[PurchaseStatus] = mapped_column(
      Enum(PurchaseStatus, native_enum=False),
      default=PurchaseStatus.DRAFT,
      nullable=False,
  )

  total_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
  currency: Mapped[str] = mapped_column(String(3), default="USD")

class PurchaseItem(TimestampMixin, Base):
  __tablename__ = "purchase_items"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  purchase_uid: Mapped[int] = mapped_column(ForeignKey("purchases.uid"), nullable=False)
  inventory_items_uid: Mapped[int] = mapped_column(
      ForeignKey("inventory_items.uid", ondelete="CASCADE"), nullable=False
  )
  og_quantity: Mapped[float] = mapped_column(Numeric(11, 2))
  quantity_purchase: Mapped[float] = mapped_column(Numeric(11, 2))
  unit_price: Mapped[float] = mapped_column(Numeric(11, 2))
  note: Mapped[str | None] = mapped_column(Text)


class PurchaseReturn(TimestampMixin, Base):
    __tablename__ = "purchase_return"

    uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    og_purchase_uid: Mapped[int | None] = mapped_column(ForeignKey("purchases.uid"))
    transaction_uid: Mapped[int] = mapped_column(ForeignKey("transactions.uid", ondelete="CASCADE"))
    return_by: Mapped[int | None]
    return_date: Mapped[datetime | None]
    note: Mapped[str | None] = mapped_column(Text)

class PurchaseReturnItem(TimestampMixin, Base):
    __tablename__ = "purchase_return_items"

    uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    purchase_return_uid: Mapped[int] = mapped_column(
        ForeignKey("purchase_return.uid"), onupdate="CASCADE"
    )
    inventory_items_uid: Mapped[int | None] = mapped_column(
        ForeignKey("inventory_items.uid", ondelete="SET NULL")
    )
    og_quantity: Mapped[float] = mapped_column(Numeric(11, 2))
    quantity_return: Mapped[float] = mapped_column(Numeric(11, 2))
    note: Mapped[str | None] = mapped_column(Text)

class Transform(TimestampMixin, Base):
    __tablename__ = "transforms"

    uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    transform_type: Mapped[TransformType] = mapped_column(
        Enum(TransformType, native_enum=False),
        nullable=False,
    )

    inventory_items_uid: Mapped[int | None] = mapped_column(
        ForeignKey("inventory_items.uid", ondelete="SET NULL"),
    )

    transaction_uid: Mapped[int] = mapped_column(
        ForeignKey("transactions.uid", ondelete="CASCADE")
    )

    quantity: Mapped[float] = mapped_column(Numeric(11, 2))
    note: Mapped[str | None] = mapped_column(Text)


class ItemTransform(TimestampMixin, Base):
  __tablename__ = "items_transform"

  uid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
  transform_uid: Mapped[int] = mapped_column(ForeignKey("transforms.uid", ondelete="CASCADE"))
  inventory_items_uid: Mapped[int | None] = mapped_column(
      ForeignKey("inventory_items.uid", ondelete="SET NULL"),
  )
  og_quantity: Mapped[float | None] = mapped_column(Numeric(11, 2))
  transform_quantity: Mapped[float | None] = mapped_column(Numeric(11, 2))


def db_init() -> None:
  with engine.begin() as connection:
    connection.execute(text("SELECT 1"))
    Base.metadata.create_all(bind=connection)
  print("Database connection successful")




