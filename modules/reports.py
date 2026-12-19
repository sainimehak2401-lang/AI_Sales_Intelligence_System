
import streamlit as st
import pandas as pd
from io import BytesIO


def render_reports():

    st.title("📊 Reports & Data Analytics")
    st.caption("Generate, view and download business reports.")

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
        st.error(f"Unable to load reports: {error}")
        return

    sales_df = pd.DataFrame(sales_data)
    customers_df = pd.DataFrame(customers_data)
    products_df = pd.DataFrame(products_data)

    st.subheader("📌 Business Summary")

    col1, col2, col3 = st.columns(3)

    revenue = 0
    if not sales_df.empty and "total_amount" in sales_df.columns:
        sales_df["total_amount"] = pd.to_numeric(
            sales_df["total_amount"], errors="coerce"
        ).fillna(0)
        revenue = sales_df["total_amount"].sum()

    with col1:
        st.metric("Total Revenue", f"₹{revenue:,.2f}")

    with col2:
        st.metric("Total Orders", len(sales_df))

    with col3:
        st.metric("Total Customers", len(customers_df))

    st.divider()

    st.subheader("📈 Sales Report")

    if not sales_df.empty:
        st.dataframe(
            sales_df,
            use_container_width=True,
            hide_index=True
        )

        if "sale_date" in sales_df.columns:
            sales_df["sale_date"] = pd.to_datetime(
                sales_df["sale_date"], errors="coerce"
            )

            monthly = (
                sales_df.dropna(subset=["sale_date"])
                .set_index("sale_date")
                .resample("ME")["total_amount"]
                .sum()
            )

            if not monthly.empty:
                st.subheader("Monthly Revenue")
                st.line_chart(monthly)

        csv_data = sales_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Sales CSV",
            data=csv_data,
            file_name="sales_report.csv",
            mime="text/csv"
        )

        excel_buffer = BytesIO()

        with pd.ExcelWriter(
            excel_buffer, engine="openpyxl"
        ) as writer:
            sales_df.to_excel(
                writer, sheet_name="Sales", index=False
            )

        st.download_button(
            "⬇️ Download Sales Excel",
            data=excel_buffer.getvalue(),
            file_name="sales_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    else:
        st.info("No sales records available yet.")

    st.divider()

    st.subheader("👥 Customer Report")

    if not customers_df.empty:
        st.dataframe(
            customers_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Customer CSV",
            data=customers_df.to_csv(index=False).encode("utf-8"),
            file_name="customers_report.csv",
            mime="text/csv"
        )
    else:
        st.info("No customer records available.")

    st.divider()

    st.subheader("📦 Product Report")

    if not products_df.empty:
        st.dataframe(
            products_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Product CSV",
            data=products_df.to_csv(index=False).encode("utf-8"),
            file_name="products_report.csv",
            mime="text/csv"
        )
    else:
        st.info("No product records available.")
