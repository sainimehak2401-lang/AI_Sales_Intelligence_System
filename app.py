
import streamlit as st

from modules.db import initialize_supabase
from modules.auth import (
    register_user,
    login_user,
    logout_user,
    reset_password_email,
    update_password
)

from modules.dashboard import render_dashboard
from modules.customers import render_customers
from modules.products import render_products
from modules.sales import render_sales
from modules.ai_features import render_ai_features
from modules.reports import render_reports
from modules.profile import render_profile


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Sales Intelligence System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3 {
    color: #60a5fa;
}

div[data-testid="stMetric"] {
    background-color: #172033;
    border: 1px solid #263449;
    padding: 18px;
    border-radius: 12px;
}

.stButton button {
    border-radius: 8px;
    min-height: 42px;
    font-weight: 600;
}

.stTextInput input {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SUPABASE CONNECTION
# ==========================================

try:
    supabase = initialize_supabase()

except Exception as error:
    st.error(f"Database Connection Error: {error}")
    st.stop()


# ==========================================
# SESSION STATE
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "session" not in st.session_state:
    st.session_state.session = None


# ==========================================
# HEADER
# ==========================================

st.markdown(
    """
    <h1 style="text-align:center;">
        📊 AI SALES INTELLIGENCE SYSTEM
    </h1>
    <p style="text-align:center;color:#94a3b8;">
        Smart Business Management | AI Analytics | Sales Intelligence
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# AUTHENTICATED USER
# ==========================================

if st.session_state.user:

    user = st.session_state.user

    with st.sidebar:

        st.title("🚀 MAIN MENU")

        st.success(
            f"Welcome, {user.email}"
        )

        st.divider()

        selected_page = st.radio(
            "Navigate",
            [
                "🏠 Dashboard",
                "👥 Customer Management",
                "📦 Product Management",
                "💰 Sales Management",
                "🤖 AI & Machine Learning",
                "📊 Reports & Analytics",
                "👤 My Profile"
            ],
            key="main_navigation"
        )

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            success, message = logout_user()

            if success:

                st.session_state.user = None
                st.session_state.session = None

                st.success(message)
                st.rerun()

            else:
                st.error(message)


    # ======================================
    # PAGE ROUTING
    # ======================================

    try:

        if selected_page == "🏠 Dashboard":

            render_dashboard()

        elif selected_page == "👥 Customer Management":

            render_customers()

        elif selected_page == "📦 Product Management":

            render_products()

        elif selected_page == "💰 Sales Management":

            render_sales()

        elif selected_page == "🤖 AI & Machine Learning":

            render_ai_features()

        elif selected_page == "📊 Reports & Analytics":

            render_reports()

        elif selected_page == "👤 My Profile":

            render_profile()

    except Exception as error:

        st.error(
            f"Page Loading Error: {error}"
        )


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

else:

    st.subheader("🔐 Account Access")

    login_tab, register_tab = st.tabs(
        [
            "🔑 Login",
            "📝 Create New Account"
        ]
    )


    # ======================================
    # LOGIN TAB
    # ======================================

    with login_tab:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your registered email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:

            if not email.strip() or not password:

                st.warning(
                    "Please enter email and password."
                )

            else:

                success, message = login_user(
                    email.strip(),
                    password
                )

                if success:

                    st.success(message)
                    st.rerun()

                else:

                    st.error(message)


        # ==================================
        # FORGOT PASSWORD
        # ==================================

        st.divider()

        with st.expander("🔒 Forgot Password?"):

            st.write(
                "Enter your registered email to receive a password reset link."
            )

            reset_email = st.text_input(
                "Registered Email",
                key="reset_email",
                placeholder="Enter your email"
            )

            if st.button(
                "Send Reset Link",
                use_container_width=True
            ):

                if not reset_email.strip():

                    st.warning(
                        "Please enter your email address."
                    )

                else:

                    success, message = reset_password_email(
                        reset_email
                    )

                    if success:

                        st.success(message)

                    else:

                        st.error(message)


    # ======================================
    # REGISTRATION TAB
    # ======================================

    with register_tab:

        st.subheader("Create Your Account")

        with st.form("registration_form"):

            full_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name"
            )

            new_email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_button:

            if (
                not full_name.strip()
                or not new_email.strip()
                or not new_password
                or not confirm_password
            ):

                st.warning(
                    "Please complete all fields."
                )

            elif len(new_password) < 8:

                st.warning(
                    "Password must be at least 8 characters."
                )

            elif new_password != confirm_password:

                st.error(
                    "Passwords do not match."
                )

            else:

                success, message = register_user(
                    new_email,
                    new_password,
                    full_name
                )

                if success:

                    st.success(message)

                    if st.session_state.get("user"):
                        st.rerun()

                else:

                    st.error(message)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <p style="text-align:center;color:#94a3b8;">
        AI Sales Intelligence System
        | Python | Streamlit | Supabase
    </p>
    """,
    unsafe_allow_html=True
)
