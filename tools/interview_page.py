import streamlit as st

from connection import get_companies, get_search

ALL = "All companies"


def simplify(question):
    """Ignore capital letters, extra spaces and the ending mark, so small changes still match."""
    return " ".join(question.lower().split()).rstrip(" ?.!")


# Same question again within an hour: use the saved answer and save the free Gemini limit.
# Streamlit compares only simple_question and company. It ignores names that start with "_".
@st.cache_data(ttl=3600, show_spinner=False)
def get_answer(simple_question, company, _question):
    return get_search().ask(_question, None if company == ALL else company)


st.title("Company Interview Questions")
st.write(
    "Choose a company and ask about its interview: rounds, coding questions, HR questions. "
    "Answers come only from seniors who gave that interview."
)

try:
    companies = get_companies()
except Exception as error:
    print("Interview page could not start:", error)      # seen only in the app logs
    st.error("This page is not available right now. Please try again later.")
    st.stop()

company = st.selectbox("Company", [ALL] + companies)

# The question box becomes empty after each question, and the company stays selected
with st.form("ask_form", clear_on_submit=True):
    question = st.text_input("Your question", max_chars=200, placeholder="How many rounds are there?").strip()
    asked = st.form_submit_button("Ask", type="primary")

if asked and question == "":
    st.warning("Please type a question first.")
elif asked:
    try:
        with st.spinner("Reading what seniors shared..."):
            answer, sources = get_answer(simplify(question), company, question)
        st.session_state.last = {"question": question, "company": company, "answer": answer, "sources": sources}
    except Exception as error:
        print("Interview page could not answer:", error)
        st.session_state.pop("last", None)
        st.error("I could not get an answer right now. Please wait a minute and try again.")

if "last" in st.session_state:
    last = st.session_state.last
    st.subheader(last["question"])
    st.caption(last["company"])
    st.markdown(last["answer"])

    if last["sources"]:
        seniors = len({row["experience_id"] for _, row in last["sources"]})
        st.markdown(f"**What seniors wrote** (from {seniors} {'senior' if seniors == 1 else 'seniors'})")
        for number, row in last["sources"]:
            with st.expander(f"[{number}] {row['company']}, {row['stage']}, {row['interview_date']}"):
                st.text(row["content"])

st.divider()
st.caption(
    "Only a few seniors have shared so far, and your interview may be different. "
    "Your question is sent to Google Gemini, so do not write personal details."
)
