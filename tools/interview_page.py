import streamlit as st

from connection import get_company_roles, get_search
from messages import show_message

ALL_COMPANIES = "All companies"
ALL_ROLES = "All roles"


def simplify(question):
    """Ignore capital letters, extra spaces and the ending mark, so small changes still match."""
    return " ".join(question.lower().split()).rstrip(" ?.!")


# Same question again within an hour: use the saved answer and save the free Gemini limit.
# Streamlit compares simple_question, company and role. It ignores names that start with "_".
@st.cache_data(ttl=3600, show_spinner=False)
def get_answer(simple_question, company, role, _question):
    return get_search().ask(
        _question,
        None if company == ALL_COMPANIES else company,
        None if role == ALL_ROLES else role,
    )


st.title("Company Interview Questions")
st.write(
    "Choose a company and a role, then ask about the interview: rounds, coding questions, HR questions. "
    "Answers come only from seniors who gave that interview."
)

try:
    company_roles = get_company_roles()
except Exception as error:
    print("Interview page could not start:", error)      # seen only in the app logs
    st.error("This page is not available right now. Please try again later.")
    st.stop()

left, right = st.columns(2)
companies = sorted({row["company"] for row in company_roles}, key=str.lower)
company = left.selectbox("Company", [ALL_COMPANIES] + companies)

# Show only the roles of the selected company
roles = sorted({row["role"] for row in company_roles if company in (ALL_COMPANIES, row["company"])}, key=str.lower)
role = right.selectbox("Role", [ALL_ROLES] + roles)

# The question box becomes empty after each question, but the company and role stay selected
with st.form("ask_form", clear_on_submit=True):
    question = st.text_input("Your question", max_chars=200, placeholder="How many rounds are there?").strip()
    asked = st.form_submit_button("Ask", type="primary")

if asked and question == "":
    show_message("Please type a question first.")
elif asked:
    try:
        with st.spinner("Reading what seniors shared..."):
            answer, sources = get_answer(simplify(question), company, role, question)
        st.session_state.last = {"question": question, "asked_for": f"{company}, {role}",
                                 "answer": answer, "sources": sources}
    except Exception as error:
        print("Interview page could not answer:", error)
        st.session_state.pop("last", None)
        show_message("I could not get an answer right now. Please wait a minute and try again.")

if "last" in st.session_state:
    last = st.session_state.last
    st.subheader(last["question"])
    st.caption(last["asked_for"])
    st.markdown(last["answer"])

    if last["sources"]:
        # One senior can have more than one box, because each round is saved as a separate part
        parts = len(last["sources"])
        seniors = len({row["experience_id"] for _, row in last["sources"]})
        st.markdown(
            f"**What seniors wrote** ({parts} {'part' if parts == 1 else 'parts'} "
            f"from {seniors} {'senior' if seniors == 1 else 'seniors'})"
        )
        for number, row in last["sources"]:
            with st.expander(f"[{number}] {row['company']}, {row['role']}, {row['stage']}, {row['interview_date']}"):
                st.text(row["content"])

st.divider()
st.caption(
    "Only a few seniors have shared so far, and your interview may be different. "
    "Your question is sent to Google Gemini, so do not write personal details."
)
