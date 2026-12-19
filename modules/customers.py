
import streamlit as st
import pandas as pd


def render_customers():
    st.title("👥 Customer Management")
    st.caption("Manage your business customers.")

    supabase = st.session_state.supabase
    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    user_id = user.id

    # ADD CUSTOMER
    st.subheader("➕ Add New Customer")

    with st.form("add_customer_form", clear_on_submit=True):
        name = st.text_input("Customer Name")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")
        city = st.text_input("City")

        submitted = st.form_submit_button("Add Customer")

        if submitted:
            if not name.strip():
                st.error("Customer name is required.")
            else:
                try:
                    supabase.table("customers").insert({
                        "user_id": user_id,
                        "name": name.strip(),
                        "email": email.strip() or None,
                        "phone": phone.strip() or None,
                        "city": city.strip() or None
                    }).execute()

                    st.success("Customer added successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Error adding customer: {error}")

    st.divider()

    # FETCH CUSTOMER DATA
    st.subheader("📋 Customer Records")

    try:
        response = (
            supabase.table("customers")
            .select("*")
            .eq("user_id", user_id)
            .order("id", desc=True)
            .execute()
        )

        customers = response.data or []

        # SEARCH
        search = st.text_input(
            "🔍 Search customers",
            placeholder="Search by name, email or city..."
        )

        if search:
            customers = [
                c for c in customers
                if search.lower() in str(c.get("name", "")).lower()
                or search.lower() in str(c.get("email", "")).lower()
                or search.lower() in str(c.get("city", "")).lower()
            ]

        # CUSTOMER SUMMARY
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Customers", len(customers))

        with col2:
            st.metric(
                "Cities Covered",
                len(set(
                    c.get("city") for c in customers
                    if c.get("city")
                ))
            )

        st.divider()

        if customers:
            st.dataframe(
                pd.DataFrame(customers),
                use_container_width=True,
                hide_index=True
            )

            # EDIT CUSTOMER
            st.subheader("✏️ Edit Customer")

            customer_options = {
                f"{c['name']} (ID: {c['id']})": c
                for c in customers
            }

            selected_label = st.selectbox(
                "Select Customer",
                list(customer_options.keys())
            )

            selected = customer_options[selected_label]

            with st.form("edit_customer_form"):
                edit_name = st.text_input(
                    "Customer Name",
                    value=selected.get("name") or ""
                )

                edit_email = st.text_input(
                    "Email",
                    value=selected.get("email") or ""
                )

                edit_phone = st.text_input(
                    "Phone",
                    value=selected.get("phone") or ""
                )

                edit_city = st.text_input(
                    "City",
                    value=selected.get("city") or ""
                )

                update = st.form_submit_button("Update Customer")

                if update:
                    if not edit_name.strip():
                        st.error("Customer name is required.")
                    else:
                        try:
                            supabase.table("customers").update({
                                "name": edit_name.strip(),
                                "email": edit_email.strip() or None,
                                "phone": edit_phone.strip() or None,
                                "city": edit_city.strip() or None
                            }).eq(
                                "id", selected["id"]
                            ).eq(
                                "user_id", user_id
                            ).execute()

                            st.success("Customer updated successfully!")
                            st.rerun()

                        except Exception as error:
                            st.error(f"Update failed: {error}")

            # DELETE CUSTOMER
            st.subheader("🗑️ Delete Customer")

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this customer."
            )

            if st.button(
                "Delete Selected Customer",
                disabled=not confirm_delete
            ):
                try:
                    supabase.table("customers").delete().eq(
                        "id", selected["id"]
                    ).eq(
                        "user_id", user_id
                    ).execute()

                    st.success("Customer deleted successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Delete failed: {error}")

        else:
            st.info("No customers found. Add your first customer!")

    except Exception as error:
        st.error(f"Could not load customers: {error}")
