
import streamlit as st


def register_user(email, password, full_name):
    try:
        supabase = st.session_state.supabase

        email = email.strip().lower()
        full_name = full_name.strip()

        if not email or not password or not full_name:
            return False, "Please fill all fields."

        if len(password) < 8:
            return False, "Password must be at least 8 characters."

        response = supabase.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": {"full_name": full_name}
            }
        })

        if not response.user:
            return False, "Registration failed."

        if response.session:
            st.session_state.user = response.user
            st.session_state.session = response.session
            supabase.postgrest.auth(
                response.session.access_token
            )
            return True, "Account created successfully! You are logged in."

        return True, (
            "Account created! Please check your email if verification is enabled."
        )

    except Exception as error:
        return False, f"Registration Error: {error}"


def login_user(email, password):
    try:
        supabase = st.session_state.supabase

        response = supabase.auth.sign_in_with_password({
            "email": email.strip().lower(),
            "password": password
        })

        if not response.user or not response.session:
            return False, "Login failed. Check your email and password."

        st.session_state.user = response.user
        st.session_state.session = response.session

        supabase.postgrest.auth(
            response.session.access_token
        )

        return True, "Login successful!"

    except Exception as error:
        return False, f"Login Error: {error}"


def reset_password_email(email):
    try:
        supabase = st.session_state.supabase

        email = email.strip().lower()

        if not email:
            return False, "Please enter your email address."

        supabase.auth.reset_password_email(email)

        return True, "Password reset email sent. Check your inbox."

    except Exception as error:
        return False, f"Password Reset Error: {error}"


def update_password(new_password):
    try:
        supabase = st.session_state.supabase

        if len(new_password) < 8:
            return False, "Password must be at least 8 characters."

        response = supabase.auth.update_user({
            "password": new_password
        })

        if not response.user:
            return False, "Password update failed."

        return True, "Password updated successfully!"

    except Exception as error:
        return False, f"Password Update Error: {error}"


def logout_user():
    try:
        supabase = st.session_state.supabase

        supabase.auth.sign_out()

        st.session_state.pop("user", None)
        st.session_state.pop("session", None)

        return True, "Logged out successfully!"

    except Exception as error:
        st.session_state.pop("user", None)
        st.session_state.pop("session", None)

        return False, str(error)
