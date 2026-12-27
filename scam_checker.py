import html
import re
from pathlib import Path

import joblib


# ---------- Clean the text ----------
def clean_text(text):
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ---------- Red flags ----------
NOT = r"(no|never|without|zero|do not|don't|does not|doesn't|not)"
FILL = r"((charge|charges|ask|take|collect|require|pay|any|for|registration|joining|application|hidden)\s+){0,4}"
SHARE = r"(share|send|enter|tell|give)"
SECRET = r"(otp|upi pin|cvv|password)"

# Sentences that say the safe thing, for example "do not share your OTP"
SAFE_PHRASES = "|".join([
    rf"\b{NOT}\s+{FILL}(fees?|charges?|deposit|payment)\b",
    r"\bfees?\s+(nahi|nahin|nhi)\s+(hai|lagegi|lagti|lete|leni|chahiye|deni)\b",
    rf"\b{NOT}\s+(ever\s+)?{SHARE}\s+(\w+\s+){{0,3}}{SECRET}\b",
    rf"\b{SECRET}\s+(\w+\s+){{0,3}}(mat|na)\s+\w+",
])

MONEY = "Asks for money"
OTP = "Asks for OTP or password"
PAPERS = "Asks for ID or bank papers"
INCOME = "Promises easy daily income"
CHAT = "Moves you to WhatsApp or Telegram"

RED_FLAGS = {
    MONEY: "|".join([
        r"\b(fees?|deposit|charges?|pay|payment|activation|recharge)\b",
        r"\b(send|transfer)\s+(\w+\s+){0,2}(rs|inr|rupees|money)\b",
        r"(\brupaye?\b|\brupees\b|\bpaise\b|\bpaisa\b|(₹|\brs\.?)\s?\d[\d,]*)\s+(\w+\s+){0,2}(bhej\w*|jama|transfer kar\w*)",
        r"\bsend\s+₹",
        r"\b(send|transfer)\s+(\w+\s+){0,2}\d{3,}(?!\s*(words|mb|kb))",
        r"\b(on|par|pe)\s+(gpay|google pay|phonepe|paytm)\b",
        r"\b(gpay|google pay|phonepe|paytm)\s+kar\w*",
    ]),
    OTP: "|".join([
        rf"\b({SHARE}|verify|submit|batao|bhejo)\s+(\w+\s+){{0,3}}{SECRET}\b",
        rf"\b{SECRET}\s+(\w+\s+){{0,2}}(batao|bata|bhejo|bhej|share|send|dijiye)\b",
    ]),
    PAPERS: r"\b(pan(?![ -]india)|aadh?aa?r|cancelled cheque|bank (account )?details|passport)\b",
    INCOME: r"^(?=.*\b(daily|roz|per day|ghar baithe)\b)(?=.*(\d{3,}|\bearn|\bkama))",
    CHAT: r"\b(whatsapp|telegram)\b",
}

ADVICE = {
    MONEY: "Do not pay. A genuine employer does not ask you to pay to get a job.",
    OTP: "Never share an OTP, PIN or password with anyone, including HR.",
    PAPERS: "HR may need these after you join. Confirm the company first, using its official website.",
    INCOME: "High pay for very easy work is a common trick. Check the company before you reply.",
    CHAT: "Ask for an email from the company's official address.",
}


def red_flags(message):
    text = re.sub(SAFE_PHRASES, " ", clean_text(message).lower())
    return [name for name, pattern in RED_FLAGS.items() if re.search(pattern, text)]


# ---------- Trained model ----------
MODEL_FOLDER = Path(__file__).parent / "models"
LONG_TEXT = 600   # in long job ads, one common word such as "pay" is not enough for a warning


def load_model():
    model = joblib.load(MODEL_FOLDER / "scam_model.joblib")
    vectorizer = joblib.load(MODEL_FOLDER / "vectorizer.joblib")
    return model, vectorizer


# ---------- Final answer ----------
def verdict(score, flags, text):
    strong = [flag for flag in flags if flag not in (PAPERS, CHAT)]   # genuine HR teams do these too
    if OTP in flags or (score >= 0.5 and strong):
        return "High risk"
    if score >= 0.5:
        return "Be careful"
    if flags and len(text) <= LONG_TEXT:
        return "Be careful"
    return "Low risk"


def check_message(message, model, vectorizer):
    text = clean_text(message)
    score = float(model.predict_proba(vectorizer.transform([text]))[0, 1])
    flags = red_flags(text)
    return verdict(score, flags, text), score, flags


# ---------- Language check ----------
def is_supported(message):
    """The model learned only English letters, so it cannot judge other scripts."""
    letters = [char for char in message if char.isalpha()]
    english = [char for char in letters if char.isascii()]
    return len(letters) > 0 and len(english) / len(letters) >= 0.7
