
import streamlit as st
from supabase import create_client, Client


def get_supabase() -> Client:
    """Create a Supabase client for the current Streamlit session."""

    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]

    return create_client(url, key)


def initialize_supabase():
    """Keep one Supabase client per Streamlit user session."""

    if "supabase" not in st.session_state:
        st.session_state.supabase = get_supabase()

    return st.session_state.supabase
