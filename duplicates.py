import re
from difflib import SequenceMatcher

# Words that do not change which company it is
EXTRA_WORDS = {"pvt", "private", "ltd", "limited", "inc", "corp", "corporation", "llp"}


# ---------- Same company, written in another way ----------
def name_words(company):
    """'Dell Pvt. Ltd.' becomes ['dell'], 'L & T' and 'L and T' become ['l&t']."""
    text = re.sub(r"\s*(&|\band\b)\s*", "&", company.lower())
    return [word for word in re.findall(r"[\w&]+", text) if word not in EXTRA_WORDS]


def find_same(company, companies):
    """Return the name we already use for this company, or None if it is a new company."""
    words = "".join(name_words(company))
    return next((name for name in companies if "".join(name_words(name)) == words), None)


def find_similar(company, companies):
    """Return a name that may be the same company. The admin decides, because L&T and L&T Finance are not the same."""
    words = name_words(company)
    for name in companies:
        other = name_words(name)
        if words == other or not words or not other:
            continue
        same_start = words[0] == other[0]                                               # Dell, Dell Technologies
        spelling = SequenceMatcher(None, " ".join(words), " ".join(other)).ratio()      # Accenture, Acenture
        if same_start or spelling >= 0.85:
            return name
    return None


# ---------- Same role ----------
def same_role(role, other):
    """'AI Engineer' and 'ai enginer' are the same role. 'Data Engineer' and 'Data Analyst' are not."""
    role, other = " ".join(name_words(role)), " ".join(name_words(other))
    return SequenceMatcher(None, role, other).ratio() >= 0.85


# ---------- Same experience, sent two times ----------
def all_words(exp):
    return set(re.findall(r"\w+", " ".join(item["text"] for item in exp["stages"]).lower()))


def find_repeat(exp, others):
    """Return another experience of the same company and role that has almost the same words, or None."""
    words = all_words(exp)
    for other in others:
        if not find_same(exp["company"], [other["company"]]) or not same_role(exp["role"], other["role"]):
            continue
        both, total = words & all_words(other), words | all_words(other)
        if total and len(both) / len(total) >= 0.8:
            return other
    return None
