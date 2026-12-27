import streamlit as st

from scam_checker import ADVICE, red_flags

st.title("Scam Checker")
st.write("Got a job message that feels odd? Paste it here before you reply or pay.")

message = st.text_area("Your message (English or Hinglish)", height=180)

if st.button("Check message", type="primary"):
    if message.strip() == "":
        st.info("Paste a message first.")
    else:
        flags = red_flags(message)
        if flags:
            st.warning("Warning signs found")
            for flag in flags:
                st.markdown(f"- **{flag}.** {ADVICE[flag]}")
        else:
            st.write("No warning signs found yet.")
