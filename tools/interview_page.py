import streamlit as st

from interview_search import InterviewSearch

ALL = "All companies"


# Connect to the database and Gemini once, not on every click
@st.cache_resource(show_spinner=False)
def get_search():
    return InterviewSearch(
        st.secrets["GOOGLE_API_KEY"], st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"]
    )


# Read the company list again after 10 minutes, so new companies appear
@st.cache_data(ttl=600, show_spinner=False)
def get_companies():
    return get_search().companies()


# Same question again within an hour: use the saved answer and save the free Gemini limit
@st.cache_data(ttl=3600, show_spinner=False)
def get_answer(question, company):
    return get_search().ask(question, None if company == ALL else company)


st.title("Interview Experiences")
st.write("Ask what seniors were asked in real interviews. Answers come only from what they shared.")

try:
    companies = get_companies()
except Exception as error:
    print("Interview Experiences could not start:", error)      # seen only in the app logs
    st.error("Interview Experiences is not available right now. Please try again later.")
    st.stop()

with st.form("ask_form"):
    company = st.selectbox("Company", [ALL] + companies)
    question = st.text_input("Your question", max_chars=200, placeholder="Which topics do they ask in the technical round?")
    asked = st.form_submit_button("Ask", type="primary")

if asked and question.strip() == "":
    st.warning("Please type a question first.")
elif asked:
    try:
        with st.spinner("Reading what seniors shared..."):
            answer, sources = get_answer(question.strip(), company)
    except Exception as error:
        print("Interview Experiences could not answer:", error)
        st.error("I could not get an answer right now. Please wait a minute and try again.")
        st.stop()

    st.markdown(answer)

    if sources:
        st.subheader("What seniors wrote")
        for number, row in sources:
            with st.expander(f"[{number}] {row['company']}, {row['stage']}, {row['interview_date']}"):
                st.text(row["content"])

st.divider()
st.caption(
    "Only a few seniors have shared so far, and your interview may be different. "
    "Your question is sent to Google Gemini, so do not write personal details."
)
