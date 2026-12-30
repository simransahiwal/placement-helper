# Placement Helper

A free website for students who are preparing for placements.

**Live website:** https://placement-mate.streamlit.app

## What it does

| Page | What you can do |
|---|---|
| Scam Checker | Paste a job message or a screenshot. It tells you how risky it is and why. |
| Company Interview Questions | Ask about a company's interview. Answers come only from seniors who gave it, and you can read what they wrote. |
| Share Your Interview | Seniors add their experience. A person checks it before it goes live. |

## How the interview answers work

1. A senior fills in the form. Phone numbers, emails and links are blocked.
2. Gemini writes a note for the admin if the text has names, rude words or advertising.
3. The admin approves it. Only then is it split into chunks (one interview round = one chunk) and stored as embeddings.
4. A junior asks a question. The 10 closest chunks are found with pgvector.
5. Gemini first lists the chunks that are useful, then writes the answer with source numbers. If nothing is useful, it says sorry.

## How the scam check works

- TF-IDF and Logistic Regression give a score from 0 to 1.
- Regex rules look for red flags, such as asking for money or an OTP.
- Both together decide the result: high risk, be careful or low risk.
- Tesseract reads the text from screenshots.

## Results

**Scam model**, tested on 3,199 job ads it had not seen (142 fake):

| Recall | Precision | PR-AUC |
|---|---|---|
| 81.0% | 68.9% | 0.850 |

I also tried MuRIL (a BERT model). It caught 103 of the 142 fake ads and Logistic Regression caught 115, so I kept the simpler model.

**Interview answers (RAG)**, tested with 26 questions, each asked 3 times:

| What I measured | First version | Now |
|---|---|---|
| Right answers | 50 of 60 | 57 of 60 |
| Said sorry when the answer was there | 7 of 60 | 0 of 60 |
| Said sorry when there was no answer | 18 of 18 | 18 of 18 |

- Search: MRR 1.00 and Recall@5 1.00 on 16 questions
- Faithfulness: 55 of 55 facts were found in the seniors' text (checked by an LLM judge)

## Limits

- The interview data is small: 5 companies and 22 chunks. I wrote the test questions myself.
- The scam model overfits a little (recall is 100% on training data and 81% on test data).
- The Indian messages used for training were made with AI, so real messages may give different results.
- The scam checker reads English and Hinglish, not Hindi script.

## Built with

Python, Streamlit, scikit-learn, Tesseract, LangChain, Gemini, Supabase (PostgreSQL + pgvector)

## Run it on your computer

```
git clone https://github.com/simransahiwal/placement-helper
cd placement-helper
pip install -r requirements.txt
streamlit run app.py
```

Tesseract must be installed. The interview pages also need a file `.streamlit/secrets.toml` with `GOOGLE_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY` and `ADMIN_PASSWORD`.

## Data credits

- **EMSCAD** (Employment Scam Aegean Dataset), University of the Aegean. Vidros, Kolias, Kambourakis and Akoglu, [Future Internet 2017, 9(1), 6](https://www.mdpi.com/1999-5903/9/1/6).
- **[Indian Scam SMS](https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited)** by Ridham115, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I used only the 126 job messages.

Made by Simran Sahiwal, M.Tech CSE, IIT Jammu.
