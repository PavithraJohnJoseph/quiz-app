import streamlit as st
import pandas as pd
import random


@st.cache_data
def load_years(file_path):
    xls = pd.ExcelFile(file_path)
    return xls.sheet_names


@st.cache_data
def load_questions_for_year(file_path, year):
    df = pd.read_excel(file_path, sheet_name=year)
    if "question" not in df.columns or "answer" not in df.columns:
        st.error(f"Sheet '{year}' must contain 'question' and 'answer' columns.")
        return []

    questions = list(zip(df["question"].astype(str), df["answer"].astype(str)))
    return random.sample(questions, min(25, len(questions)))


# ------------------- Streamlit UI -------------------

st.title("📘 Year-Based Quiz App")

file_path = "./quiz.xlsx"   # your Excel file

# 1. Load available years
try:
    years = load_years(file_path)
except Exception as e:
    st.error("Could not load the Excel file. Check the file name and location.")
    st.stop()

st.subheader("Choose a year to begin")
year = st.selectbox("Select year:", years)

start_button = st.button("Start Quiz")

if start_button:
    questions = load_questions_for_year(file_path, year)

    if questions:
        st.session_state["questions"] = questions
        st.session_state["index"] = 0
        st.session_state["score"] = 0
        st.session_state["started"] = True


# 2. Quiz page
if "started" in st.session_state and st.session_state["started"]:
    idx = st.session_state["index"]
    questions = st.session_state["questions"]

    if idx < len(questions):
        q, a = questions[idx]

        st.subheader(f"Question {idx+1} of {len(questions)}")
        st.write(q)

        user_input = st.text_input("Your answer:", key=f"answer_{idx}")

        if st.button("Submit Answer"):
            if user_input.strip().lower() == a.lower():
                st.success("Correct!")
                st.session_state["score"] += 1
            else:
                st.error(f"Wrong! Correct answer: {a}")

            st.session_state["index"] += 1
            st.rerun()

    else:
        st.success(f"Quiz complete! Final score: {st.session_state['score']} / {len(questions)}")
        st.session_state["started"] = False