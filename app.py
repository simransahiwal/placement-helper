import streamlit as st

st.set_page_config(page_title="Placement Helper", page_icon="🎓")


def home():
    st.title("Placement Helper")
    st.write("Simple tools for students who are looking for a job or internship.")

    with st.container(border=True):
        st.subheader("Company Interview Questions")
        st.write("Have an interview soon? See what the company asked your seniors.")
        with st.container(horizontal=True):      # buttons side by side
            if st.button("Ask a question", icon="💬", type="primary"):
                st.switch_page(interview_page)
            if st.button("Share your interview", icon="✍️"):
                st.switch_page(share_page)

    with st.container(border=True):
        st.subheader("Scam Checker")
        st.write("Got a job message that feels odd? Check it before you reply or pay.")
        if st.button("Check a message", icon="🔎", type="primary"):
            st.switch_page(scam_page)

    st.subheader("Coming soon")
    st.markdown(
        "- **Offer Letter Explainer:** understand the bond, notice period and salary\n"
        "- **Interview Tracker:** keep all your interview rounds in one place\n"
        "- **Job Finder:** find openings that match your resume"
    )


home_page = st.Page(home, title="Home", icon="🏠", default=True)
interview_page = st.Page("tools/interview_page.py", title="Company Interview Questions", icon="💬", url_path="Interview_Questions")
share_page = st.Page("tools/share_page.py", title="Share Your Interview", icon="✍️", url_path="Share_Interview")
scam_page = st.Page("tools/scam_page.py", title="Scam Checker", icon="🔎", url_path="Scam_Checker")
admin_page = st.Page("tools/admin_page.py", title="Admin", icon="🔒", url_path="Admin", visibility="hidden")

page = st.navigation([home_page, interview_page, share_page, scam_page, admin_page])

# When the user moves to another page, forget the old answer or message, so every page opens fresh
if st.session_state.get("open_page") != page.title:
    for key in ["last", "shared", "result", "scan_text", "scan_id", "deleted"]:
        st.session_state.pop(key, None)
    st.session_state.open_page = page.title

# Admin button at the top right of every page. The Admin page asks for the password.
if page.title != "Admin":
    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button("Admin", icon="🔒"):
            st.switch_page(admin_page)

page.run()
