from datetime import date

import streamlit as st

from connection import get_companies, get_experiences, get_search
from duplicates import find_same
from interview_search import private_details
from messages import show_message

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
ROUND_TYPES = ["Technical", "Managerial", "HR", "Group discussion", "Other"]
MAX_PENDING = 100   # stop taking new entries if too many are waiting


def find_problem(company, role, rounds, all_text, agreed):
    """Return the first problem in the form, or None if everything is fine."""
    if not company or not role:
        return "Please fill in the company and the role."
    if any(len(text) < 10 for text in rounds):
        return "Please write something for each round. If you forgot it, write: I do not remember."
    if private_details(all_text):
        return f"Please remove the {' and '.join(private_details(all_text))} first."
    if not agreed:
        return "Please tick the box that allows us to show your experience."
    return None


st.title("Share Your Interview")

if st.session_state.get("shared"):
    st.success("Thank you! Your experience will appear after we check it.", icon="✅")
    if st.button("Share another interview"):
        del st.session_state.shared
        st.rerun()
    st.stop()

st.write("Help your juniors. It does not matter if you were selected or not.")

try:
    companies = get_companies()
except Exception as error:
    print("Share page could not start:", error)
    st.error("This page is not available right now. Please try again later.")
    st.stop()

company = st.text_input("Company", max_chars=60, placeholder="Type the company name")
if companies:
    st.caption(f"Already on this website: {', '.join(companies)}. If yours is here, write it the same way.")
role = st.text_input("Role", max_chars=100, placeholder="Software Engineer Intern")

left, right = st.columns(2)
this_year = date.today().year
month = left.selectbox("Month", MONTHS, index=date.today().month - 1)
year = right.selectbox("Year", range(this_year, this_year - 5, -1))

online_test = st.text_area("Online test (leave empty if there was none)", max_chars=2000,
                           placeholder="How many questions, and on which topics?")

count = st.number_input("How many interview rounds did you attend?", min_value=0, max_value=8, value=1)
round_names, round_texts = [], []
for number in range(1, count + 1):
    kind = st.selectbox(f"Round {number} type", ROUND_TYPES, key=f"kind_{number}")
    round_names.append(f"Round {number}: {kind}")
    round_texts.append(st.text_area(f"What did they ask in round {number}?", max_chars=3000, key=f"text_{number}").strip())

all_rounds = st.checkbox("These are all the rounds of this process")
advice = st.text_area("Advice for juniors (optional)", max_chars=1000)

st.caption("Do not write names, phone numbers, or anything the company asked you to keep secret.")
agreed = st.checkbox("You can show my experience on this website, without my name")

if st.button("Submit", type="primary"):
    company, role = " ".join(company.split()), role.strip()
    # Use the same spelling as before, so "dell" and "Dell Pvt Ltd" both become "Dell"
    company = find_same(company, companies) or company

    stages = [{"stage": "Online assessment", "text": online_test.strip()}] if online_test.strip() else []
    stages += [{"stage": name, "text": text} for name, text in zip(round_names, round_texts)]
    if advice.strip():
        stages.append({"stage": "Advice", "text": advice.strip()})

    all_text = " ".join([company, role] + [item["text"] for item in stages])
    problem = find_problem(company, role, round_texts, all_text, agreed)
    if not problem and not stages:
        problem = "Please write about the online test or at least one round."

    if problem:
        show_message(problem)
    else:
        try:
            with st.spinner("Saving your experience..."):
                if len(get_search().list_experiences("pending")) >= MAX_PENDING:
                    show_message("Many experiences are waiting to be checked. Please try again after a few days.")
                    st.stop()
                get_search().submit(company, role, f"{month} {year}", stages, all_rounds)
                get_experiences.clear()      # so the Admin page shows the new one right away
        except Exception as error:
            print("Could not save the experience:", error)
            show_message("I could not save it. Please try again in a minute.")
            st.stop()
        st.session_state.shared = True
        st.rerun()

st.divider()
st.caption("Your text is checked by Google Gemini and by a person before it is shown.")
