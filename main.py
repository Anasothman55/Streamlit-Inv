import streamlit as st
from typing import  List, TypeAlias,Any
from src.models import db_init

st.set_page_config(layout="wide")  # 👈 Add this

def page_nav():
  transaction_page = st.Page(
    page='src/pages/transaction.py',
    title='Transactions',
    default=True,
    icon=":material/inventory_2:"
  )

  inventory_page = st.Page(
    page="src/pages/inventory.py",
    title='Inventory',
    icon=":material/inventory_2:"
  )

  items_page = st.Page(
    page='src/pages/items.py',
    title='Items',
    icon=":material/inventory_2:"
  )

  categories_page = st.Page(
    page='src/pages/categories.py',
    title='Categories',
    icon=":material/category:"
  )


  asset_movement_page = st.Page(
    page='src/pages/asset_movement.py',
    title='Asset Movement'
  )




  return st.navigation(
    {
      "View": [transaction_page,categories_page, inventory_page, items_page],
      "Transactions": [asset_movement_page]
    }
  )



def main():


  pg = page_nav()
  pg.run()


if __name__ == "__main__":
  db_init()
  main()


















