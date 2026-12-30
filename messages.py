import streamlit as st

SECONDS = 6


def show_message(text, icon="⚠️"):
    """Show a short message in the corner. It goes away by itself after a few seconds."""
    st.toast(text, icon=icon, duration=SECONDS)
