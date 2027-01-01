import csv
import hmac
import io
import json
import time
from datetime import date

import streamlit as st

from connection import get_experiences, get_search
from duplicates import find_repeat, find_same, find_similar
from messages import show_message

# One row: the title on the left, the buttons on the right
header = st.container(horizontal=True, vertical_alignment="center")
header.title("Admin")

# ---------- Password ----------
if not st.session_state.get("is_admin"):
    with st.form("login"):
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Open", type="primary"):
            time.sleep(1)     # makes guessing slow
            if hmac.compare_digest(password.encode(), st.secrets["ADMIN_PASSWORD"].encode()):
                st.session_state.is_admin = True
                st.rerun()
            show_message("Wrong password.", "error")
    st.stop()

backup_place = header.empty()       # the backup button comes here, after the data is loaded
if header.button("Log out", icon="🔒"):
    del st.session_state.is_admin
    st.rerun()


def make_backup(rows):
    """Turn all experiences into one CSV file. Excel and Google Sheets can open it."""
    file = io.StringIO()
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, "stages": json.dumps(row["stages"], ensure_ascii=False)})
    return file.getvalue().encode("utf-8-sig")     # utf-8-sig keeps Hindi letters correct in Excel


def use_name(key, name):
    """Put the name we already use into the Company box."""
    st.session_state[f"company_{key}"] = name


def show(exp):
    """Show one experience with boxes to correct it, and buttons to publish or delete it."""
    key = exp["id"]
    names = sorted({other["company"] for other in approved if other["id"] != key})
    roles = sorted({other["role"] for other in approved if other["id"] != key})
    pending = exp["status"] == "pending"
    title = f"{exp['role']}, {exp['interview_date']}"
    if pending:                                       # published ones already have the company name above them
        title = f"{exp['company']}, {title}"

    if st.session_state.get("saved_id") == key:       # just saved, show the message above its box
        show_message(st.session_state.pop("admin_message", ""), "success")
        del st.session_state.saved_id

    # Waiting entries are open. Published ones are closed, and a new key closes them again after saving.
    with st.expander(title, expanded=pending, key=f"box_{key}_{st.session_state.get('changes', 0)}"):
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

        buttons = st.container(horizontal=True)
        save = buttons.button("Approve" if pending else "Save changes", type="primary", key=f"save_{key}")
        delete = buttons.button("Reject and delete" if pending else "Delete", key=f"delete_{key}")

        if save:
            if exp["company"] == "" or exp["role"] == "" or any(item["text"] == "" for item in exp["stages"]):
                show_message("Every box needs some text.")
            else:
                # Use the same spelling as before, so the lists do not show one name two times
                exp["company"] = find_same(exp["company"], names) or exp["company"]
                exp["role"] = find_same(exp["role"], roles) or exp["role"]
                with st.spinner("Saving, please wait..."):
                    get_search().publish(exp)
                finish(f"{exp['company']} is saved. Juniors can see it now.", saved_id=None if pending else key)

        if delete:
            get_search().delete(key)
            finish(f"{exp['company']} is deleted. Deleted by mistake? Press Undo.", deleted=exp)


def finish(message, saved_id=None, deleted=None):
    """Remember the message and the last deleted entry, then load the page again with the new data."""
    st.cache_data.clear()                  # show the change on the other pages right away
    st.session_state.admin_message = message
    st.session_state.saved_id = saved_id
    st.session_state.deleted = deleted
    st.session_state.changes = st.session_state.get("changes", 0) + 1
    st.rerun()


# After approve, delete or undo the message is here, above the next waiting entry
if "admin_message" in st.session_state and st.session_state.get("saved_id") is None:
    show_message(st.session_state.pop("admin_message"), "success")

# One click deletes, so keep the last deleted entry here until the next action
if st.session_state.get("deleted"):
    gone = st.session_state.deleted
    with st.container(border=True, horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.write(f"🗑️ **{gone['company']}**, {gone['role']}")
        if st.button("Undo", icon="↩️", type="primary"):
            get_search().restore(gone)
            finish(f"{gone['company']} is back. It is waiting for approval.")

waiting = get_experiences("pending")
approved = get_experiences("approved")

# Backup of everything in the database. "ignore" means the page does not load again after the click.
if waiting or approved:
    backup_place.download_button(
        "Backup", make_backup(waiting + approved), icon="⬇️", mime="text/csv",
        file_name=f"placement_helper_backup_{date.today()}.csv", on_click="ignore",
        help="Every experience, also the ones that are waiting. Keep this file private.",
    )

st.subheader(f"Waiting for approval ({len(waiting)})")
if not waiting:
    st.caption("Nothing is waiting right now.")
for exp in waiting:
    show(exp)

# One box for each company, with all its experiences inside
st.subheader(f"Published ({len(approved)})")
groups = {}
for exp in approved:
    groups.setdefault(exp["company"], []).append(exp)
for company, group in sorted(groups.items(), key=lambda item: item[0].lower()):
    with st.container(border=True):
        st.markdown(f"**{company}**")
        for exp in group:
            show(exp)
