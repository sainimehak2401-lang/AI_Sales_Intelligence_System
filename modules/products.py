
import streamlit as st
import pandas as pd


def render_products():
    st.title("📦 Product Management")
    st.caption("Manage products, prices, categories and inventory.")

    supabase = st.session_state.supabase
    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    user_id = user.id

    # ADD PRODUCT
    st.subheader("➕ Add New Product")

    with st.form("add_product_form", clear_on_submit=True):
        name = st.text_input("Product Name")
        category = st.selectbox(
            "Category",
            ["Electronics", "Clothing", "Shoes", "Accessories",
             "Home", "Beauty", "Food", "Other"]
        )
        price = st.number_input("Product Price", min_value=0.0, step=10.0)
        stock = st.number_input("Stock Quantity", min_value=0, step=1)

        submitted = st.form_submit_button("Add Product")

        if submitted:
            if not name.strip():
                st.error("Product name is required.")
            else:
                try:
                    supabase.table("products").insert({
                        "user_id": user_id,
                        "name": name.strip(),
                        "category": category,
                        "price": price,
                        "stock": stock
                    }).execute()

                    st.success("Product added successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not add product: {error}")

    st.divider()

    # VIEW PRODUCTS
    st.subheader("📋 Product Inventory")

    try:
        response = (
            supabase.table("products")
            .select("*")
            .eq("user_id", user_id)
            .order("id", desc=True)
            .execute()
        )

        products = response.data or []

        search = st.text_input("🔍 Search products")

        if search:
            products = [
                p for p in products
                if search.lower() in str(p.get("name", "")).lower()
                or search.lower() in str(p.get("category", "")).lower()
            ]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Products", len(products))

        with col2:
            st.metric("Total Stock", sum(p.get("stock", 0) or 0 for p in products))

        with col3:
            st.metric(
                "Inventory Value",
                f"₹{sum(float(p.get('price', 0) or 0) * int(p.get('stock', 0) or 0) for p in products):,.2f}"
            )

        st.divider()

        if products:
            st.dataframe(
                pd.DataFrame(products),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("✏️ Edit Product")

            options = {
                f"{p['name']} (ID: {p['id']})": p
                for p in products
            }

            selected_label = st.selectbox(
                "Select Product",
                list(options.keys())
            )

            selected = options[selected_label]

            with st.form("edit_product_form"):
                edit_name = st.text_input(
                    "Product Name",
                    value=selected.get("name") or ""
                )

                edit_category = st.text_input(
                    "Category",
                    value=selected.get("category") or ""
                )

                edit_price = st.number_input(
                    "Price",
                    min_value=0.0,
                    value=float(selected.get("price") or 0),
                    step=10.0
                )

                edit_stock = st.number_input(
                    "Stock",
                    min_value=0,
                    value=int(selected.get("stock") or 0),
                    step=1
                )

                update = st.form_submit_button("Update Product")

                if update:
                    if not edit_name.strip():
                        st.error("Product name is required.")
                    else:
                        try:
                            supabase.table("products").update({
                                "name": edit_name.strip(),
                                "category": edit_category.strip(),
                                "price": edit_price,
                                "stock": edit_stock
                            }).eq(
                                "id", selected["id"]
                            ).eq(
                                "user_id", user_id
                            ).execute()

                            st.success("Product updated successfully!")
                            st.rerun()

                        except Exception as error:
                            st.error(f"Update failed: {error}")

            st.subheader("🗑️ Delete Product")

            confirm = st.checkbox("Confirm product deletion")

            if st.button("Delete Selected Product", disabled=not confirm):
                try:
                    supabase.table("products").delete().eq(
                        "id", selected["id"]
                    ).eq(
                        "user_id", user_id
                    ).execute()

                    st.success("Product deleted successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Delete failed: {error}")

        else:
            st.info("No products found. Add your first product!")

    except Exception as error:
        st.error(f"Could not load products: {error}")
