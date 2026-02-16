from typing import List

import streamlit as st
from sqlalchemy.orm import selectinload
import pandas as pd

from datetime import datetime
from decimal import Decimal

from src.crud import TransactionCrud, AssetMovementCrud, ItemsCrud, InventoryItemCrud
from src.database import SessionLocal
from src.enums import TransactionType
from src.models import Transaction, AssetMovement, Item, InventoryItem
from src.schemas import TransactionSchema, AssetMovementSchema, InventoryItemSchema



@st.dialog("Create Asset Movement")
def create_asset_movement():
  st.title("Asset Movement")

  with TransactionCrud() as v:
    transaction = v.get_all(orderby=Transaction.created_at)

  if not transaction:
    st.warning("No transactions available")
    st.stop()

  with InventoryItemCrud() as v:
    inv_item = v.get_all(selectinload(InventoryItem.Item), selectinload(InventoryItem.Inventory))

  if not inv_item:
    st.warning("No inventory items available")
    st.stop()

  st.write("create asset movement")
  with st.form(key="c_asset_movement"):
    selected_transaction = st.selectbox(
        "Select Transaction",
        options=transaction,
        format_func=lambda i: i.title
    )
    selected_inventory_item = st.selectbox(
        "Select Item",
        options=inv_item,
        format_func=lambda i: f"{i.Item.sky}, {i.Inventory.title}"
    )
    quantity_move = st.number_input(
        "Quantity Move",
        min_value= 0.0,
    )

    col1,separate, col2 = st.columns([1,2,1])

    with col1:
      submit = st.form_submit_button("Submit")

    with col2:
      cancel = st.form_submit_button("Cancel")

  if submit:
    try:
      with SessionLocal() as db:
        with db.begin():
          c = AssetMovementCrud(db)
          asset_movement, new_quantity = c.create(AssetMovementSchema.CreateAssetMovement(
            transaction_uid = selected_transaction.uid,
            inventory_items_uid= selected_inventory_item.uid,
            quantity_move= Decimal(str(quantity_move)),

          ),operation=selected_transaction.operation)

      st.success(f"Movement created with")
      st.rerun()
    except Exception as e:
      st.error(str(e))
      st.json(e.__dict__)

  if cancel:
    st.rerun()

def main():

  st.title("Asset Movement")

  limit = st.selectbox("Transaction per page", [10, 25, 50, 100], index=0)
  with AssetMovementCrud() as c:
      total_transaction = c.get_count()
  total_pages = max(1, (total_transaction + limit - 1) // limit)
  page = st.selectbox("Page", list(range(1, total_pages + 1)), index=0)

  with AssetMovementCrud() as c:
    transaction = c.get_all(
    selectinload(AssetMovement.Transaction),
    selectinload(AssetMovement.InventoryItem)
        .selectinload(InventoryItem.Item),
    selectinload(AssetMovement.InventoryItem)
        .selectinload(InventoryItem.Inventory),
      page=page, limit= limit
    )

    data = []

    for i in transaction:
        data.append({
            "Movement ID": i.uid,
            "Invoice #": i.Transaction.invoice_number,
            "Transaction Title": i.Transaction.title,
            "User": i.Transaction.individual,
            "Type": i.Transaction.transaction_type.name,
            "Operation": i.Transaction.operation,
            "Date": i.Transaction.transaction_datetime.strftime("%Y-%m-%d %H:%M"),
            "Inventory": i.Inventory.title if i.Inventory else None,
            "Item Name": i.InventoryItem.Item.names if i.InventoryItem else None,
            "Brand": i.InventoryItem.Item.brand if i.InventoryItem else None,
            "Moved Qty": float(i.quantity_move),
            "Original Qty": float(i.og_quantity),
        })

    df = pd.DataFrame(data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


if __name__ == "__main__":
  main()











