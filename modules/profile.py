
import streamlit as st


def render_profile():

    st.title("👤 My Profile")
    st.caption("View your account information.")

    user = st.session_state.get("user")

    if not user:
        st.warning("Please login first.")
        return

    supabase = st.session_state.supabase

    st.subheader("Account Information")

    st.text_input(
        "Email Address",
        value=user.email or "",
        disabled=True
    )

    st.text_input(
        "User ID",
        value=str(user.id),
        disabled=True
    )

    st.divider()

    st.subheader("Profile Details")

    try:
        response = (
            supabase.table("profiles")
            .select("*")
            .eq("id", user.id)
            .maybe_single()
            .execute()
        )

        profile = response.data or {}

        full_name = st.text_input(
            "Full Name",
            value=profile.get("full_name") or ""
        )

        if st.button("Save Profile"):

            if not full_name.strip():
                st.error("Please enter your name.")

            else:
                try:
                    supabase.table("profiles").upsert({
                        "id": user.id,
                        "full_name": full_name.strip()
                    }).execute()

                    st.success("Profile saved successfully!")

                except Exception as error:
                    st.error(f"Profile update failed: {error}")

    except Exception as error:
        st.error(f"Could not load profile: {error}")
