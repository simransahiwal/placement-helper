import time

import streamlit as st

# Hide the message and its empty space after 6 seconds, and move the page if the message is outside the screen
HIDE_AND_SCROLL = """
<style>
div:has(> [class*="st-key-message_"]) { overflow: hidden; max-height: 20rem; scroll-margin: 6rem; animation: hide 0.5s 6s forwards; }
@keyframes hide { to { opacity: 0; max-height: 0; margin-bottom: -1rem; } }
</style>
<script>document.querySelector('[class*="st-key-message_"]')?.parentElement.scrollIntoView({ block: "nearest" });</script>
"""


def show_message(text, kind="warning"):
    """Show a red (error), yellow (warning) or green (success) message that goes away by itself."""
    boxes = {"error": (st.error, "🚫"), "warning": (st.warning, "⚠️"), "success": (st.success, "✅")}
    box, icon = boxes[kind]
    with st.container(key=f"message_{time.time_ns()}", gap=None):      # a new key each time, so the 6 seconds start again
        box(text, icon=icon)
        st.html(HIDE_AND_SCROLL, unsafe_allow_javascript=True)
