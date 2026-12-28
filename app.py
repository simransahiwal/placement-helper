import streamlit as st

st.set_page_config(page_title="Placement Helper", page_icon="🎓")


def home():
    st.title("Placement Helper")
    st.write("Simple tools for students who are looking for a job or internship.")

    with st.container(border=True):
        st.subheader("Interview Experiences")
        st.write("Have an interview soon? See what seniors were asked in real interviews.")
        st.page_link(interview_page, label="Ask a question", icon="💬")

    with st.container(border=True):
        st.subheader("Scam Checker")
        st.write("Got a job message that feels odd? Check it before you reply or pay.")
        st.page_link(scam_page, label="Check a message", icon="🔎")

    st.subheader("Coming soon")
    st.markdown(
        "- **Offer Letter Explainer:** understand the bond, notice period and salary\n"
        "- **Interview Tracker:** keep all your interview rounds in one place\n"
        "- **Job Finder:** find openings that match your resume"
    )


home_page = st.Page(home, title="Home", icon="🏠", default=True)
interview_page = st.Page("tools/interview_page.py", title="Interview Experiences", icon="💬", url_path="Interview_Experiences")
scam_page = st.Page("tools/scam_page.py", title="Scam Checker", icon="🔎", url_path="Scam_Checker")

st.navigation([home_page, interview_page, scam_page]).run()
