import streamlit as st
import pandas as pd

from src.crud import CategoriesCrud
from src.schemas import CategorySchema as Schema



def go_back():
  if "id" in st.query_params:
    del st.query_params["id"]


def main():

  params = st.query_params
  category_id = params.get("id", [None])

  if category_id[0]:
    # Show single category
    try:
      category_id = int(category_id)
    except ValueError:
      st.error("Invalid category ID")
      return

    with CategoriesCrud() as c:
      category = c.get_one("uid", category_id)

    if category:
      st.header(category.title)
      st.write(category.description)
      st.button("← Back to all categories", on_click=lambda: st.query_params.clear())
    else:
      st.error("Category not found")

  else:


    st.title("Category Management")

    st.write('create category')
    with st.form(key='category'):
      title: str = st.text_input("Enter a title")
      description: str | None = st.text_area("Enter a description",height=200 )

      submit: bool = st.form_submit_button("Submit")

    if submit:
      try:
        with CategoriesCrud() as c:
          category = c.create(body=Schema.CreateCategory(title=title, description=description))
          st.success(f"Category created with uid: {category.title}")
      except Exception as e:
        st.error(str(e))
        st.json(e.__dict__)

    # Show all categories
    with CategoriesCrud() as c:
      categories = c.get_all()

    df = pd.DataFrame(
      ({"ID": cat.uid, "Title": cat.title, "Description": cat.description, "Items": item_count} for cat, item_count in categories)
    )
    df["Select"] = False

    st.subheader("All Categories")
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
      disabled=["ID", "Title", "Description", "Items"]
    )

    # Check if any row is selected
    selected_rows = edited_df[edited_df["Select"] == True]
    if not selected_rows.empty:
      selected_id = selected_rows.iloc[0]["ID"]
      st.query_params["id"] = str(selected_id)
      st.rerun()


if __name__ == "__main__":
  main()


