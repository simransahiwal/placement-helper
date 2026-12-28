import hmac
import time

import streamlit as st

from connection import get_search

st.title("Admin")

# ---------- Password ----------
if not st.session_state.get("is_admin"):
    with st.form("login"):
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Open", type="primary"):
            time.sleep(1)     # makes guessing slow
            if hmac.compare_digest(password.encode(), st.secrets["ADMIN_PASSWORD"].encode()):
                st.session_state.is_admin = True
                st.rerun()
            st.error("Wrong password.")
    st.stop()


def show(exp):
    """Show one experience with boxes to correct it, and buttons to publish or delete it."""
    key = exp["id"]
    pending = exp["status"] == "pending"

    with st.expander(f"{exp['company']}, {exp['role']}, {exp['interview_date']}", expanded=pending):
        if exp["ai_note"]:
            st.info(f"AI check: {exp['ai_note']}")

        exp["company"] = st.text_input("Company", exp["company"], key=f"company_{key}").strip()
        exp["stages"] = [
            {"stage": item["stage"],
             "text": st.text_area(item["stage"], item["text"], key=f"stage_{key}_{i}").strip()}
            for i, item in enumerate(exp["stages"])
        ]
        exp["all_rounds"] = st.checkbox("These are all the rounds", exp["all_rounds"], key=f"all_{key}")

        if st.button("Approve" if pending else "Save changes", type="primary", key=f"save_{key}"):
            if exp["company"] == "" or any(item["text"] == "" for item in exp["stages"]):
                st.warning("The company and every box need some text.")
            else:
                with st.spinner("Making chunks and vectors..."):
                    get_search().publish(exp)
                finish("Published. Juniors can see it now.")

        sure = st.checkbox("I want to delete this", key=f"sure_{key}")
        if st.button("Reject and delete" if pending else "Delete", disabled=not sure, key=f"delete_{key}"):
            get_search().delete(key)
            finish("Deleted.")


def finish(message):
    st.cache_data.clear()                  # show the change on the other pages right away
    st.session_state.admin_message = message
    st.rerun()


if "admin_message" in st.session_state:
    st.success(st.session_state.pop("admin_message"))

pending = get_search().list_experiences("pending")
st.subheader(f"Waiting for approval ({len(pending)})")
for exp in pending:
    show(exp)

approved = get_search().list_experiences("approved")
st.subheader(f"Published ({len(approved)})")
for exp in approved:
    show(exp)
