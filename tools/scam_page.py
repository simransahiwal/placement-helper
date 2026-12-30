import streamlit as st

from messages import show_message
from scam_checker import ADVICE, check_message, is_supported, load_model
from screenshot_reader import read_screenshot


# Streamlit's upload box does not accept Ctrl+V, so this small script adds it.
# It takes the pasted image and puts it in the upload box.
PASTE_SCRIPT = """
<script>
if (!window.pasteReady) {
  window.pasteReady = true;
  window.focus();
  const findBox = () => document.querySelector('[data-testid="stFileUploader"] input[type="file"]');

  document.addEventListener("paste", async (event) => {
    const image = [...event.clipboardData.files].find((file) => file.type.startsWith("image/"));
    if (!image) return;                       // normal text paste, do nothing

    if (!findBox()) {                         // Screenshot is not selected yet, so select it
      const button = [...document.querySelectorAll("button")].find((b) => b.innerText.includes("Screenshot"));
      if (!button) return;
      button.click();
      for (let i = 0; i < 50 && !findBox(); i++) await new Promise((done) => setTimeout(done, 100));
      if (!findBox()) return;
    }

    const files = new DataTransfer();
    files.items.add(image);
    findBox().files = files.files;
    findBox().dispatchEvent(new Event("change", { bubbles: true }));
  });
}
</script>
"""


# The answer is at the top, but the Check button is at the bottom, so move the page up
SCROLL_UP = """<script>document.querySelector('[data-testid="stMain"]').scrollTo(0, 0);</script>"""


# Load the model once, not on every click
@st.cache_resource(show_spinner=False)
def get_model():
    return load_model()


def check(message):
    """Check the message and remember the result, or show what is wrong with it."""
    if message.strip() == "":
        show_message("The message is empty. Please add some text first.")
    elif not is_supported(message):
        show_message("I cannot read Hindi script yet. Please type the message in English letters, for example: aapka interview kal hai")
    else:
        with st.spinner("Checking your message..."):
            answer, score, flags = check_message(message, *get_model())
        st.session_state.pop("scan_text", None)      # forget the screenshot text
        st.session_state.pop("scan_id", None)
        st.session_state.result = {"message": message, "answer": answer, "score": score, "flags": flags}
        st.rerun()


# ---------- Screen 1: add a message ----------
def show_screenshot_text(file):
    """Show the text from the screenshot in a box, so the user can correct it before the check."""
    if st.session_state.get("scan_id") != file.file_id:      # new screenshot, read it only once
        with st.spinner("Reading your screenshot..."):
            try:
                st.session_state.scan_text = read_screenshot(file)
            except Exception:
                st.session_state.scan_text = ""
        st.session_state.scan_id = file.file_id

    left, right = st.columns([1, 2])
    left.image(file)

    if st.session_state.scan_text == "":
        right.warning("I could not find any text. Try a clearer screenshot, or choose Text and paste the message.")
        return

    message = right.text_area(
        "Text from your screenshot. Correct any wrong word here.",
        value=st.session_state.scan_text, height=260, key=f"text_{file.file_id}",
    )
    if right.button("Check message", type="primary"):
        st.session_state.last_choice = "📷 Screenshot"
        check(message)


def show_input():
    st.html(PASTE_SCRIPT, unsafe_allow_javascript=True)
    st.write("Got a job or internship message that feels odd? Check it before you reply or pay.")

    choice = st.segmented_control(
        "What do you have?", ["📷 Screenshot", "✏️ Text"],
        default=st.session_state.get("last_choice"), width="stretch",
    )

    if choice == "📷 Screenshot":
        file = st.file_uploader("Add your screenshot, or paste it with Ctrl+V", type=["png", "jpg", "jpeg"])
        if file:
            show_screenshot_text(file)

    elif choice == "✏️ Text":
        message = st.text_area("Paste your message (English or Hinglish)", height=180)
        if st.button("Check message", type="primary"):
            st.session_state.last_choice = choice
            check(message)


# ---------- Screen 2: show the answer ----------
def show_result(result):
    st.html(SCROLL_UP, unsafe_allow_javascript=True)

    if result["answer"] == "High risk":
        st.error("**High risk.** This looks like a scam. Do not pay or share anything.", icon="🚨")
    elif result["answer"] == "Be careful":
        st.warning("**Be careful.** Confirm with the company before you reply.", icon="⚠️")
    else:
        st.success("**Low risk.** No strong warning signs, but this does not prove it is genuine.", icon="✅")

    if result["answer"] != "Low risk":
        st.subheader("Why?")
        for flag in result["flags"]:
            st.markdown(f"- **{flag}.** {ADVICE[flag]}")
        if result["score"] >= 0.5:
            st.markdown("- **The wording is similar to known scams.**")

    st.subheader("Before you reply")
    st.markdown(
        "- Find this job on the company's own website.\n"
        "- Contact the company using details from that website, not from this message.\n"
        "- Already paid? Call **1930** or report it at [cybercrime.gov.in](https://cybercrime.gov.in)."
    )

    with st.expander("See the text I checked"):
        st.text(result["message"])

    if st.button("Check another message", type="primary"):
        del st.session_state.result
        st.rerun()


st.title("Scam Checker")

if "result" in st.session_state:
    show_result(st.session_state.result)
else:
    show_input()

st.divider()
st.caption(
    "For job and internship messages only, not bank, parcel or bill messages. This tool can be wrong. "
    "It does not save your message or screenshot, but hide names and phone numbers before you add them."
)
