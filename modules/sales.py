
import streamlit as st
import pandas as pd


def render_sales():
    st.title("💰 Sales Management")
    st.caption("Record and manage your business sales.")

    supabase = st.session_state.supabase
    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    user_id = user.id

    # LOAD CUSTOMERS AND PRODUCTS
    try:
        customers = (
            supabase.table("customers")
            .select("id, name")
            .eq("user_id", user_id)
            .execute()
        ).data or []

        products = (
            supabase.table("products")
            .select("id, name, price, stock")
            .eq("user_id", user_id)
            .execute()
        ).data or []

    except Exception as error:
        st.error(f"Could not load records: {error}")
        return

    st.subheader("➕ Record New Sale")

    if not customers:
        st.warning("Please add a customer first.")
        return

    if not products:
        st.warning("Please add a product first.")
        return

    customer_options = {
        f"{c['name']} (ID: {c['id']})": c
        for c in customers
    }

    product_options = {
        f"{p['name']} (Stock: {p['stock']})": p
        for p in products
    }

    with st.form("add_sale_form"):
        customer_label = st.selectbox(
            "Select Customer",
            list(customer_options.keys())
        )

        product_label = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            step=1
        )

        payment_status = st.selectbox(
            "Payment Status",
            ["Paid", "Pending"]
        )

        selected_product = product_options[product_label]
        unit_price = float(selected_product["price"])
        total_amount = unit_price * quantity

        st.metric("Total Amount", f"₹{total_amount:,.2f}")

        submitted = st.form_submit_button("Save Sale")

        if submitted:
            if quantity > int(selected_product["stock"]):
                st.error("Not enough stock available.")

            else:
                selected_customer = customer_options[customer_label]

                try:
                    supabase.table("sales").insert({
                        "user_id": user_id,
                        "customer_id": selected_customer["id"],
                        "product_id": selected_product["id"],
                        "quantity": int(quantity),
                        "unit_price": unit_price,
                        "total_amount": total_amount,
                        "payment_status": payment_status
                    }).execute()

                    new_stock = (
                        int(selected_product["stock"])
                        - int(quantity)
                    )

                    supabase.table("products").update({
                        "stock": new_stock
                    }).eq(
                        "id", selected_product["id"]
                    ).eq(
                        "user_id", user_id
                    ).execute()

                    st.success("Sale recorded successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not record sale: {error}")

    st.divider()

    # SALES HISTORY
    st.subheader("📋 Sales History")

    try:
        sales = (
            supabase.table("sales")
            .select("*")
            .eq("user_id", user_id)
            .order("id", desc=True)
            .execute()
        ).data or []

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Orders", len(sales))

        with col2:
            revenue = sum(
                float(s.get("total_amount") or 0)
                for s in sales
                if s.get("payment_status") == "Paid"
            )
            st.metric("Paid Revenue", f"₹{revenue:,.2f}")

        with col3:
            pending = sum(
                float(s.get("total_amount") or 0)
                for s in sales
                if s.get("payment_status") == "Pending"
            )
            st.metric("Pending Amount", f"₹{pending:,.2f}")

        if sales:
            st.dataframe(
                pd.DataFrame(sales),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No sales recorded yet.")

    except Exception as error:
        st.error(f"Could not load sales history: {error}")
