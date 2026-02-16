import streamlit as st
from sqlalchemy.orm import selectinload

from datetime import datetime
import pandas as pd

from src.config import get_operation
from src.crud import ItemsCrud, TransactionCrud
from src.enums import TransactionType
from src.models import AssetMovement, Transaction, InventoryItem
from src.schemas import TransactionSchema
from src.pages.asset_movement import create_asset_movement

def go_back():
  if "id" in st.query_params:
    del st.query_params["id"]


def main():

  params = st.query_params
  param_uid = params.get("id", [None])

  if param_uid[0]:
    try:
      param_uid = int(param_uid)
    except ValueError:
      st.error("Invalid Transaction ID")
      return

    with TransactionCrud() as c:
      transaction: Transaction = c.get_one(
        field="uid",
        value=param_uid,
        selection_load=[
          selectinload(Transaction.AssetMovement)
            .selectinload(AssetMovement.InventoryItem)
                .selectinload(InventoryItem.Item),
          selectinload(Transaction.AssetMovement)
              .selectinload(AssetMovement.InventoryItem)
                  .selectinload(InventoryItem.Inventory),
        ]
      )

    if not transaction:
        st.error("❌ Transaction not found")
        st.stop()

    # ---------- Top Navigation ----------
    with st.container():
        col1, col2, col3 = st.columns([1, 6, 2])

        # Back Button
        with col1:
            st.button("← Back", use_container_width=True, on_click=lambda: st.query_params.clear())

        # Transaction Title
        with col2:
            st.markdown(
                f"""
                <div style="font-size:28px; font-weight:700;">
                    💸 {transaction.title}
                </div>
                """,
                unsafe_allow_html=True
            )

        # Individual Badge
        with col3:
            st.markdown(
                f"""
                <div style="text-align:right;">
                    <span style="
                        padding:6px 14px;
                        border-radius:20px;
                        background-color:#2563eb;
                        color:white;
                        font-weight:600;
                        font-size:14px;
                    ">
                        {transaction.individual}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("---")

    # ---------- Main Info Section ----------
    st.subheader("📋 Transaction Details")
    with st.container():
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Transaction Type:** {transaction.transaction_type.name}")
            st.markdown(f"**Operation:** {transaction.operation.name if transaction.operation else '—'}")
        with col2:
            st.markdown(f"**Invoice Number:** {transaction.invoice_number}")
            st.markdown(f"**Date:** {transaction.transaction_datetime.strftime('%Y-%m-%d %H:%M:%S')}")

    # ---------- Note Section ----------
    if transaction.note:
        with st.container():
            st.markdown("### 📝 Note")
            st.write(transaction.note)

    st.markdown("---")

    # ---------- Asset Movements Section ----------
    st.subheader("🏗 Asset Movements")

    if transaction.AssetMovement:
      asset_data = []

      for am in transaction.AssetMovement:
          inv_item = am.InventoryItem
          if inv_item and inv_item.Item and inv_item.Inventory:
              asset_data.append({
                  "Item UID": inv_item.Item.uid,
                  "Sky": inv_item.Item.sky,
                  "Name": inv_item.Item.names,
                  "Unit": inv_item.Item.unit,
                  "Inventory": inv_item.Inventory.title,
                  "Current Quantity": float(inv_item.quantity),  # current quantity in inventory
                  "Moved Quantity": float(am.quantity_move),      # quantity moved in this transaction
                  "Original Quantity": float(am.og_quantity),    # original quantity before movement
              })
          else:
              asset_data.append({
                  "Item UID": inv_item.Item.uid if inv_item and inv_item.Item else "—",
                  "Sky": inv_item.Item.sky if inv_item and inv_item.Item else "—",
                  "Name": inv_item.Item.names if inv_item and inv_item.Item else "—",
                  "Unit": inv_item.Item.unit if inv_item and inv_item.Item else "—",
                  "Inventory": inv_item.Inventory.title if inv_item and inv_item.Inventory else "—",
                  "Current Quantity": float(inv_item.quantity) if inv_item else "—",
                  "Moved Quantity": float(am.quantity_move),
                  "Original Quantity": float(am.og_quantity),
              })

      # Convert to DataFrame and display
      df = pd.DataFrame(asset_data)

      st.dataframe(df, use_container_width=True)
    else:
      st.info("No asset movements recorded for this transaction.")


  else:

    st.title("Transaction Management")


    st.write("create transaction")
    with st.form(key="c_transaction"):
      title: str = st.text_input("Transaction title", max_chars=64)
      individual: str = st.text_input("Transaction individual", max_chars=128)
      transaction_type: TransactionType = st.selectbox("Select Type", options=list(TransactionType), format_func=lambda i: i.title())
      transaction_datetime: datetime = st.datetime_input("Transaction date", max_value=datetime.now())

      note: str = st.text_area("Note", height=200)
      submit = st.form_submit_button("Submit")

    if submit:
      operation = get_operation(transaction_type)
      try:
        with TransactionCrud() as c:
          transaction = c.create(TransactionSchema.CreateTransaction(
            title=title,
            individual=individual,
            transaction_type=transaction_type,
            transaction_datetime=transaction_datetime,
            operation=operation,
            note=note,
          ))
        st.success(f"Inventory created with uid: {transaction.title}")
      except Exception as e:
        st.error(str(e))
        st.json(e.__dict__)

    if st.button("Asset Movement"):
      create_asset_movement()

    limit = st.selectbox("Transaction per page", [10, 25, 50, 100], index=0)
    with TransactionCrud() as c:
        total_transaction = c.get_count()
    total_pages = max(1, (total_transaction + limit - 1) // limit)
    page = st.selectbox("Page", list(range(1, total_pages + 1)), index=0)

    with TransactionCrud() as c:
      transaction = c.get_all(
        page=page, limit= limit
      )

    df = pd.DataFrame(
      ({
        "ID": i.uid,
        "Invoice":i.invoice_number,
        "Title": i.title,
        "Individual": i.individual,
        "Date": i.transaction_datetime,
        "Type":i.transaction_type ,
        "operation": i.operation,
        "Note": i.note
      } for i in transaction)
    )
    df["Select"] = False

    st.subheader("All Items")
    edited_df = st.data_editor(
      df,
      use_container_width=True,
      hide_index=True,
      column_config={
        "Select": st.column_config.CheckboxColumn(
          "View",
          help="Select to view details",
          default=False,
        )
      },
      disabled=["ID", "Invoice", "Title", "Individual",'Date','Type','operation','Note']
    )

    # Check if any row is selected
    selected_rows = edited_df[edited_df["Select"] == True]
    if not selected_rows.empty:
      selected_id = selected_rows.iloc[0]["ID"]
      st.query_params["id"] = str(selected_id)
      st.rerun()

if __name__ == "__main__":
  main()


