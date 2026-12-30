import hmac
import time

import streamlit as st

from connection import get_search
from duplicates import find_repeat, find_same, find_similar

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


def use_name(key, name):
    """Put the name we already use into the Company box."""
    st.session_state[f"company_{key}"] = name


def show(exp):
    """Show one experience with boxes to correct it, and buttons to publish or delete it."""
    key = exp["id"]
    names = sorted({other["company"] for other in approved if other["id"] != key})
    roles = sorted({other["role"] for other in approved if other["id"] != key})
    pending = exp["status"] == "pending"
    is_open = pending or st.session_state.get("open_id") == key     # keep it open after saving

    with st.expander(f"{exp['company']}, {exp['role']}, {exp['interview_date']}", expanded=is_open):
        if exp["ai_note"]:
            st.info(f"AI check: {exp['ai_note']}")

        # The same company with another name
        exp["company"] = st.text_input("Company", exp["company"], key=f"company_{key}").strip()
        similar = find_similar(exp["company"], names)
        if pending and similar and not find_same(exp["company"], names):
            st.warning(f"We already have {similar}. Is this the same company?")
            st.button(f"Yes, use {similar}", key=f"use_{key}", on_click=use_name, args=(key, similar))

        exp["role"] = st.text_input("Role", exp["role"], key=f"role_{key}").strip()

        # The same experience sent two times: same company, same role and almost the same words
        repeat = find_repeat(exp, approved + [other for other in waiting if other["id"] < key]) if pending else None
        if repeat:
            st.warning(f"Almost the same as another entry: {repeat['company']}, {repeat['role']}, "
                       f"{repeat['interview_date']}. If it is a repeat, delete this one.")

        exp["stages"] = [
            {"stage": item["stage"],
             "text": st.text_area(item["stage"], item["text"], key=f"stage_{key}_{i}").strip()}
            for i, item in enumerate(exp["stages"])
        ]
        exp["all_rounds"] = st.checkbox("These are all the rounds", exp["all_rounds"], key=f"all_{key}")

        if st.button("Approve" if pending else "Save changes", type="primary", key=f"save_{key}"):
            if exp["company"] == "" or exp["role"] == "" or any(item["text"] == "" for item in exp["stages"]):
                st.warning("Every box needs some text.")
            else:
                # Use the same spelling as before, so the lists do not show one name two times
                exp["company"] = find_same(exp["company"], names) or exp["company"]
                exp["role"] = find_same(exp["role"], roles) or exp["role"]
                with st.spinner("Saving, please wait..."):
                    get_search().publish(exp)
                # After "Approve" the box closes. After "Save changes" it stays open.
                finish(f"{exp['company']} is saved. Juniors can see it now.", None if pending else key)

        if st.session_state.get("saved_id") == key:       # message right below the button
            st.success("Saved. You do not need to click again.", icon="✅")

        sure = st.checkbox("I want to delete this", key=f"sure_{key}")
        if st.button("Reject and delete" if pending else "Delete", disabled=not sure, key=f"delete_{key}"):
            get_search().delete(key)
            finish(f"{exp['company']} is deleted.")


def finish(message, saved_id=None):
    """Remember the message, then load the page again with the new data."""
    st.cache_data.clear()                  # show the change on the other pages right away
    st.session_state.admin_message = message
    st.session_state.saved_id = saved_id
    st.session_state.open_id = saved_id
    st.rerun()


# This message appears in the corner, so it is seen from any part of the page
if "admin_message" in st.session_state:
    st.toast(st.session_state.pop("admin_message"), icon="✅", duration="long")

waiting = get_search().list_experiences("pending")
approved = get_search().list_experiences("approved")

st.subheader(f"Waiting for approval ({len(waiting)})")
for exp in waiting:
    show(exp)

# All experiences of one company are shown together
st.subheader(f"Published ({len(approved)})")
groups = {}
for exp in approved:
    groups.setdefault(exp["company"], []).append(exp)
for company, group in sorted(groups.items(), key=lambda item: item[0].lower()):
    st.markdown(f"**{company}** ({len(group)} {'experience' if len(group) == 1 else 'experiences'})")
    for exp in group:
        show(exp)

st.session_state.pop("saved_id", None)     # show the saved message only once
