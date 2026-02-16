import streamlit as st
import pandas as pd
from pydantic import AnyHttpUrl

from src.crud import CategoriesCrud, InventoryCrud
from src.schemas import InventorySchema as Schema



def go_back():
  if "id" in st.query_params:
    del st.query_params["id"]


def main():

  params = st.query_params
  inv_id = params.get("id", [None])

  if inv_id[0]:
    # Show single inventory
    try:
      inv_id = int(inv_id)
    except ValueError:
      st.error("Invalid inventory ID")
      return

    with InventoryCrud() as c:
      inventory = c.get_one("uid", inv_id)

    if inventory:

      with st.container():
        st.subheader("Inventory Details")
        st.markdown(f"**Title:** {inventory.title}")
        st.markdown(f"**Location:** {inventory.locations}")

        if inventory.is_active:
            st.markdown("**Status:** 🟢 Active")
        else:
            st.markdown("**Status:** 🔴 Inactive")

      st.button("← Back to all inventory", on_click=lambda: st.query_params.clear())
    else:
      st.error("Inventory not found")

  else:

    st.title("Inventory Management")

    st.write('create inventory')
    with st.form(key='c_inv'):
      title: str = st.text_input("Enter a title")
      location: AnyHttpUrl | None = st.text_input("Enter a Location")

      submit: bool = st.form_submit_button("Submit")

    if submit:
      try:
        with InventoryCrud() as c:
          inv = c.create(body=Schema.CreateInventory(title=title, locations=location))
          st.success(f"Inventory created with uid: {inv.title}")
      except Exception as e:
        st.error(str(e))
        st.json(e.__dict__)


    with InventoryCrud() as c:
      inventory = c.get_all()

    df = pd.DataFrame(
      ({"ID": i.uid, "Title": i.title, "Location": i.locations, "Status": i.is_active} for i in inventory)
    )
    df["Select"] = False

    st.subheader("All Inventory")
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
      disabled=["ID", "Title", "Location", "Status"]
    )

    # Check if any row is selected
    selected_rows = edited_df[edited_df["Select"] == True]
    if not selected_rows.empty:
      selected_id = selected_rows.iloc[0]["ID"]
      st.query_params["id"] = str(selected_id)
      st.rerun()


if __name__ == "__main__":
  main()


