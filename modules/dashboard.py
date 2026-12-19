
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render_dashboard():

    st.title("📊 Business Intelligence Dashboard")
    st.caption("Real-time overview of your business performance")

    supabase = st.session_state.supabase
    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    user_id = user.id

    try:
        sales_data = (
            supabase.table("sales")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        ).data or []

        customers_data = (
            supabase.table("customers")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        ).data or []

        products_data = (
            supabase.table("products")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        ).data or []

    except Exception as error:
        st.error(f"Dashboard data loading failed: {error}")
        return

    sales = pd.DataFrame(sales_data)
    customers = pd.DataFrame(customers_data)
    products = pd.DataFrame(products_data)

    # DATA PREPARATION
    revenue = 0
    total_orders = len(sales)
    paid_revenue = 0
    pending_revenue = 0

    if not sales.empty:

        sales["total_amount"] = pd.to_numeric(
            sales["total_amount"], errors="coerce"
        ).fillna(0)

        revenue = sales["total_amount"].sum()

        if "payment_status" in sales.columns:

            paid = sales[
                sales["payment_status"].astype(str).str.lower() == "paid"
            ]

            pending = sales[
                sales["payment_status"].astype(str).str.lower() == "pending"
            ]

            paid_revenue = paid["total_amount"].sum()
            pending_revenue = pending["total_amount"].sum()

    total_customers = len(customers)
    total_products = len(products)

    stock = 0

    if not products.empty and "stock" in products.columns:
        products["stock"] = pd.to_numeric(
            products["stock"], errors="coerce"
        ).fillna(0)

        stock = products["stock"].sum()

    # WELCOME
    st.success("Welcome to your Business Intelligence Dashboard!")

    st.divider()

    # KPI CARDS
    st.subheader("📌 Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Revenue",
        f"₹{revenue:,.2f}"
    )

    c2.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    c3.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    c4.metric(
        "Total Products",
        f"{total_products:,}"
    )

    c5, c6, c7 = st.columns(3)

    c5.metric("Paid Revenue", f"₹{paid_revenue:,.2f}")
    c6.metric("Pending Revenue", f"₹{pending_revenue:,.2f}")
    c7.metric("Available Stock", f"{stock:,.0f}")

    st.divider()

    # REVENUE CHART
    st.subheader("📈 Sales Revenue Analytics")

    if not sales.empty and "sale_date" in sales.columns:

        sales["sale_date"] = pd.to_datetime(
            sales["sale_date"], errors="coerce"
        )

        chart_data = sales.dropna(subset=["sale_date"]).copy()

        if not chart_data.empty:

            monthly = (
                chart_data.set_index("sale_date")
                .resample("ME")["total_amount"]
                .sum()
                .reset_index()
            )

            fig = px.area(
                monthly,
                x="sale_date",
                y="total_amount",
                title="Monthly Revenue Trend",
                markers=True
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#161b22",
                plot_bgcolor="#161b22",
                font_color="white",
                xaxis_title="Month",
                yaxis_title="Revenue (₹)"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Valid sales dates are not available.")

    else:
        st.info("Add sales records to view revenue analytics.")

    st.divider()

    # PAYMENT ANALYSIS
    st.subheader("💳 Payment Status Analysis")

    if not sales.empty and "payment_status" in sales.columns:

        payment_data = (
            sales.groupby("payment_status")["total_amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            payment_data,
            names="payment_status",
            values="total_amount",
            hole=0.5,
            title="Revenue by Payment Status"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#161b22",
            font_color="white"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Payment information will appear after sales are added.")

    st.divider()

    # TOP PRODUCTS
    st.subheader("📦 Product Inventory")

    if not products.empty:

        display_columns = [
            col for col in ["name", "category", "price", "stock"]
            if col in products.columns
        ]

        st.dataframe(
            products[display_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No products added yet.")

    st.divider()

    # RECENT SALES
    st.subheader("🧾 Recent Sales")

    if not sales.empty:

        recent_sales = sales.copy()

        if "sale_date" in recent_sales.columns:
            recent_sales = recent_sales.sort_values(
                "sale_date", ascending=False
            )

        st.dataframe(
            recent_sales.head(10),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No sales transactions available yet.")

    st.divider()

    # CUSTOMER ANALYTICS
    st.subheader("👥 Customer Analytics")

    if not customers.empty:

        col1, col2 = st.columns(2)

        col1.metric("Registered Customers", total_customers)

        if "city" in customers.columns:
            cities = customers["city"].dropna().nunique()
        else:
            cities = 0

        col2.metric("Cities Covered", cities)

        if "city" in customers.columns:
            city_data = (
                customers["city"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            city_data.columns = ["City", "Customers"]

            fig = px.bar(
                city_data,
                x="City",
                y="Customers",
                title="Customers by City"
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#161b22",
                plot_bgcolor="#161b22",
                font_color="white"
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Customer analytics will appear after adding customers.")

    st.caption("AI Sales Intelligence System | Business Analytics")
