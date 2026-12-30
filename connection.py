import streamlit as st

from interview_search import InterviewSearch


# Connect to the database and Gemini once, and use the same connection on every page
@st.cache_resource(show_spinner=False)
def get_search():
    return InterviewSearch(
        st.secrets["GOOGLE_API_KEY"], st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"]
    )


# Read the lists again after 10 minutes, so new companies and roles appear
@st.cache_data(ttl=600, show_spinner=False)
def get_companies():
    return get_search().companies()


@st.cache_data(ttl=600, show_spinner=False)
def get_company_roles():
    return get_search().company_roles()


# The Admin page uses this, so it does not ask the database again on every click
@st.cache_data(ttl=600, show_spinner=False)
def get_experiences(status):
    return get_search().list_experiences(status)
