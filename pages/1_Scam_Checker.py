import streamlit as st

st.title("Scam Checker")
st.write("Got a job message that feels odd? Paste it here before you reply or pay.")

message = st.text_area("Your message (English or Hinglish)", height=180)

if st.button("Check message", type="primary"):
    if message.strip() == "":
        st.info("Paste a message first.")
    else:
        st.write("You pasted", len(message.split()), "words.")
