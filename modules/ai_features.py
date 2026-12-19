
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression


def render_ai_features():

    st.title("🤖 AI & Machine Learning")
    st.caption("AI-powered sales analytics and customer intelligence")

    supabase = st.session_state.supabase
    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    user_id = user.id

    try:
        sales_response = (
            supabase.table("sales")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )

        customers_response = (
            supabase.table("customers")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )

        sales = pd.DataFrame(sales_response.data or [])
        customers = pd.DataFrame(customers_response.data or [])

    except Exception as error:
        st.error(f"Could not load analytics data: {error}")
        return

    # CUSTOMER SEGMENTATION
    st.header("👥 Customer Segmentation")

    if not sales.empty and "customer_id" in sales.columns:

        sales["total_amount"] = pd.to_numeric(
            sales["total_amount"], errors="coerce"
        ).fillna(0)

        customer_data = (
            sales.groupby("customer_id")
            .agg(
                Total_Spending=("total_amount", "sum"),
                Total_Orders=("id", "count")
            )
            .reset_index()
        )

        if len(customer_data) >= 2:

            clusters = min(3, len(customer_data))

            model = KMeans(
                n_clusters=clusters,
                random_state=42,
                n_init=10
            )

            customer_data["Segment"] = model.fit_predict(
                customer_data[["Total_Spending", "Total_Orders"]]
            )

            st.dataframe(
                customer_data,
                use_container_width=True,
                hide_index=True
            )

            st.info(
                "Customers are grouped into segments based on "
                "their spending and order activity."
            )

        else:
            st.info("At least 2 customers with sales are required.")

    else:
        st.info("Add sales records to generate customer segments.")

    st.divider()

    # SALES PREDICTION
    st.header("📈 Sales Prediction")

    if not sales.empty and "sale_date" in sales.columns:

        sales["sale_date"] = pd.to_datetime(
            sales["sale_date"], errors="coerce"
        )

        sales["total_amount"] = pd.to_numeric(
            sales["total_amount"], errors="coerce"
        )

        sales = sales.dropna(
            subset=["sale_date", "total_amount"]
        )

        if not sales.empty:

            monthly_sales = (
                sales.set_index("sale_date")
                .resample("ME")["total_amount"]
                .sum()
                .reset_index()
            )

            monthly_sales["Month_Number"] = np.arange(
                len(monthly_sales)
            )

            if len(monthly_sales) >= 2:

                model = LinearRegression()

                model.fit(
                    monthly_sales[["Month_Number"]],
                    monthly_sales["total_amount"]
                )

                next_month = len(monthly_sales)

                prediction = model.predict(
                    pd.DataFrame({
                        "Month_Number": [next_month]
                    })
                )[0]

                prediction = max(0, float(prediction))

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Predicted Next Month Sales",
                        f"₹{prediction:,.2f}"
                    )

                with col2:
                    st.metric(
                        "Historical Months",
                        len(monthly_sales)
                    )

                st.line_chart(
                    monthly_sales.set_index("sale_date")[
                        "total_amount"
                    ]
                )

                st.caption(
                    "This is a basic trend-based estimate, "
                    "not a guaranteed forecast."
                )

            else:
                st.info(
                    "At least 2 months of sales history are required."
                )

    else:
        st.info("Sales records are required for prediction.")

    st.divider()

    # BUSINESS INSIGHTS
    st.header("💡 AI Business Insights")

    if not sales.empty:

        total_revenue = pd.to_numeric(
            sales["total_amount"], errors="coerce"
        ).fillna(0).sum()

        total_orders = len(sales)

        average_order = (
            total_revenue / total_orders
            if total_orders else 0
        )

        st.metric("Total Revenue", f"₹{total_revenue:,.2f}")
        st.metric("Total Orders", total_orders)
        st.metric("Average Order Value", f"₹{average_order:,.2f}")

        if total_orders > 0:
            st.success(
                f"Your business has recorded {total_orders} orders "
                f"with total revenue of ₹{total_revenue:,.2f}."
            )

        if not customers.empty:
            st.info(
                f"You currently have {len(customers)} customers "
                "registered in your system."
            )

    else:
        st.info("Add sales records to generate business insights.")
