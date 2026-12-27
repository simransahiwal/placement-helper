import streamlit as st

from scam_checker import ADVICE, check_message, load_model


@st.cache_resource   # load the model once, not on every click
def get_model():
    return load_model()


st.title("Scam Checker")
st.write("Got a job message that feels odd? Paste it here before you reply or pay.")

message = st.text_area("Your message (English or Hinglish)", height=180)

if st.button("Check message", type="primary"):
    if message.strip() == "":
        st.info("Paste a message first.")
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

st.caption("This tool can be wrong. Use it as a warning, not as a final decision.")
