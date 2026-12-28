import streamlit as st

from scam_checker import ADVICE, check_message, is_supported, load_model
from screenshot_reader import read_screenshot


# Load the model once, not on every click
@st.cache_resource(show_spinner="Checking your message...")
def get_model():
    return load_model()


# Runs when a screenshot is added: read its text and put it in the message box
def fill_from_screenshot():
    file = st.session_state.screenshot
    st.session_state.image_error = ""
    if file is None:
        return
    try:
        text = read_screenshot(file)
    except Exception:
        text = ""
    if text:
        st.session_state.message = text
        st.session_state.check_now = True
    else:
        st.session_state.image_error = "I could not read any text in this image. Try a clearer screenshot or paste the message."


st.title("Scam Checker")
st.write("Got a job or internship message that feels odd? Check it here before you reply or pay.")
st.write("This tool checks only job and internship messages, not bank, parcel or bill messages.")

st.file_uploader(
    "Add a screenshot (optional)", type=["png", "jpg", "jpeg"],
    key="screenshot", on_change=fill_from_screenshot,
)
if st.session_state.get("image_error"):
    st.warning(st.session_state.image_error)

message = st.text_area(
    "Your message (English or Hinglish)", key="message", height=180,
    help="Text from your screenshot appears here. Fix any wrong words before you check.",
)

clicked = st.button("Check message", type="primary")
if clicked or st.session_state.pop("check_now", False):
    if message.strip() == "":
        st.info("Add a screenshot or paste a message first.")
    elif not is_supported(message):
        st.info("I cannot read Hindi script yet. Please type the message in English letters, for example: aapka interview kal hai")
    else:
        model, vectorizer = get_model()
        answer, score, flags = check_message(message, model, vectorizer)

        if answer == "High risk":
            st.error("**High risk.** This looks like a scam. Do not pay or share anything.")
        elif answer == "Be careful":
            st.warning("**Be careful.** Confirm with the company before you reply.")
        else:
            st.success("**Low risk.** No strong warning signs, but this does not prove it is genuine.")

        if answer != "Low risk":
            st.subheader("Why?")
            for flag in flags:
                st.markdown(f"- **{flag}.** {ADVICE[flag]}")
            if score >= 0.5:
                st.markdown("- **The wording is similar to known scams.**")

        st.subheader("Before you reply")
        st.markdown(
            "- Find this job on the company's own website.\n"
            "- Contact the company using details from that website, not from this message.\n"
            "- Already paid? Call **1930** or report it at [cybercrime.gov.in](https://cybercrime.gov.in)."
        )

st.caption(
    "This tool can be wrong. Use it as a warning, not as a final decision. "
    "This app does not save your message or screenshot, but hide names and phone numbers before you add them."
)
