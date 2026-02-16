
import streamlit as st
import pandas as pd
from pydantic import AnyHttpUrl
from decimal import Decimal
from sqlalchemy.orm import Session, selectinload
from rich import print

from src.models import InventoryItem, Item
from src.crud import CategoriesCrud, InventoryCrud, ItemsCrud, InventoryItemCrud
from src.enums import ItemStatus
from src.schemas import ItemsSchema, InventoryItemSchema
from src.database import SessionLocal


def go_back():
  if "id" in st.query_params:
    del st.query_params["id"]


def main():

  params = st.query_params
  item_uid = params.get("id", [None])

  if item_uid[0]:
    try:
      item_uid = int(item_uid)
    except ValueError:
      st.error("Invalid inventory ID")
      return

    with ItemsCrud() as c:
      item = c.get_one("uid", item_uid,
        selectinload(Item.InventoryItem).selectinload(InventoryItem.Inventory),
        selectinload(Item.Category)
      )

    if not item:
        st.error("❌ Item not found")
        st.stop()

    # ---------- Top Navigation ----------

    with st.container(border=True):

      col1, col2, col3 = st.columns([1, 6, 2])
      with col1:
        st.button("←", use_container_width=True,
          on_click=lambda: st.query_params.clear())

      # Title
      with col2:
        st.markdown(
          f"""
          <div style="font-size:28px; font-weight:700;">
              📦 {item.sky}
          </div>
          """,
          unsafe_allow_html=True
        )

      # Status Badge
      with col3:
        status_color = "#16a34a" if item.status.name == "ACTIVE" else "#dc2626"

        st.markdown(
          f"""
          <div style="
            text-align:right;
          ">
            <span style="
              padding:6px 14px;
              border-radius:20px;
              background-color:{status_color};
              color:white;
              font-weight:600;
              font-size:14px;
            ">
                {item.status.name}
            </span>
          </div>
          """,
          unsafe_allow_html=True
        )

    # ---------- Main Info Section ----------

    st.subheader("📋 Item Information")

    with st.container(border=True):

      col1, col2 = st.columns(2)

      # LEFT SIDE
      with col1:
        st.markdown("### 🔎 Basic Info")

        st.markdown(f"""
        **UID**  
        {item.uid}
    
        **Barcode**  
        {item.barcode or "—"}
    
        **Unit**  
        {item.unit}
        """)

      # RIGHT SIDE
      with col2:
        st.markdown("### 🏷 Classification")

        st.markdown(f"""
        **Category**  
        {item.Category.title if item.Category else "—"}
    
        **Brand**  
        {item.brand or "—"}
    
        **Names**  
        {item.names}
        """)

    st.write("")

    # ---------- Description ----------
    with st.container(border=True):
        st.markdown("### 📝 Description")
        st.write(item.description or "No description provided")

    # ---------- Inventory Section ----------
    st.subheader("🏬 Inventory Locations")

    if item.InventoryItem:
      inventory_data = []
      total_quantity = 0

      for inv_item in item.InventoryItem:
        inventory_data.append({
          "Inventory": inv_item.Inventory.title,
          "Quantity": inv_item.quantity
        })
        total_quantity += inv_item.quantity

      col_total, _ = st.columns([1, 4])
      with col_total:
        st.metric("Total Quantity", total_quantity)

      st.dataframe(
        inventory_data,
        use_container_width=True,
        hide_index=True
      )
    else:
        st.info("No inventory records available.")

  else:

    st.title("Items Management")

    st.write('create item')
    with InventoryCrud() as v:
      inventories = v.get_all()
    with CategoriesCrud() as cv:
      categories = cv.get_all()
      categories = [c[0] for c in categories]

    with st.form(key='c_item'):
      sky: str = st.text_input("Enter a SKY", max_chars=256)
      names: str = st.text_input("Name",max_chars=64)
      barcode: str | None = st.text_input("Enter a Barcode", max_chars=128)
      inventory_uid: int  = st.selectbox("Select Inventory", options=inventories, format_func=lambda i: i.title ).uid
      category_uid : int = st.selectbox("Select Category", options=categories, format_func=lambda i: i.title ).uid
      quantity_input = st.number_input("Quantity", min_value=0.0, step=0.01)
      brand: str | None = st.text_input("Brand",max_chars=64)
      unit: str = st.text_input("Unit",max_chars=64)
      status: ItemStatus = st.selectbox("Select Status", options=list(ItemStatus), format_func=lambda i: i.title())
      description: str | None = st.text_area("Enter a description",height=200 )

      submit: bool = st.form_submit_button("Submit")

    if submit:
      try:
        with SessionLocal() as db:
          with db.begin():
            c = ItemsCrud(db)
            item = c.create(body=ItemsSchema.CreateItem(
              sky=sky,
              barcode=barcode,
              status= status,
              names=names,
              brand=brand,
              unit=unit,
              description=description,
              categories_uid=category_uid
            ))
            it= InventoryItemCrud(db)
            it.create(body=InventoryItemSchema.CreateInventoryItem(inventory_uid=inventory_uid,item_uid=item.uid, quantity=Decimal(str(quantity_input))))

            db.refresh(item)
            sky_name = item.sky
        st.success(f"Inventory created with uid: {sky_name}")
      except Exception as e:
        st.error(str(e))
        st.json(e.__dict__)


    limit_options = [10, 25, 50, 100]
    limit = st.selectbox("Items per page", limit_options, index=0)

    # --- Get total items efficiently ---
    with ItemsCrud() as c:
        total_items = c.get_count()  # fast query
    total_pages = max(1, (total_items + limit - 1) // limit)
    page = st.selectbox("Page", list(range(1, total_pages + 1)), index=0)

    with ItemsCrud() as c:
      items = c.get_all(page=page, limit= limit)

    df = pd.DataFrame(
      ({
        "ID": i.uid,
        "SKY": i.sky,
        "Name": i.names,
        "Brand":i.brand ,
        "Status": i.status,
        "Unit": i.unit,
        "Barcode":i.barcode,
        "Description": i.description
      } for i in items)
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
      disabled=["ID", "SKY", "Name", "Brand",'Status','Unit','Quantity','Barcode','Description']
    )

    # Check if any row is selected
    selected_rows = edited_df[edited_df["Select"] == True]
    if not selected_rows.empty:
      selected_id = selected_rows.iloc[0]["ID"]
      st.query_params["id"] = str(selected_id)
      st.rerun()


if __name__ == "__main__":
  main()







