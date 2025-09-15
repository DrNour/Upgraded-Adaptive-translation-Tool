import streamlit as st
import pandas as pd
import difflib
import time
import random
import os

from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from sacrebleu.metrics import CHRF, TER

# -------------------------
# Utility functions
# -------------------------
def evaluate_translation(student, reference):
    smoothie = SmoothingFunction().method4

    # BLEU
    bleu = sentence_bleu([reference.split()], student.split(), smoothing_function=smoothie)

    # chrF and TER
    chrf = CHRF().corpus_score([student], [[reference]]).score
    ter = TER().corpus_score([student], [[reference]]).score

    # Edit Distance
    edit_distance = difflib.SequenceMatcher(None, student, reference).ratio()
    edit_distance_score = round((1 - edit_distance) * 100, 2)

    return round(bleu, 2), round(chrf, 2), round(ter, 2), edit_distance_score

def highlight_diff(student, reference):
    matcher = difflib.SequenceMatcher(None, reference.split(), student.split())
    highlighted = ""
    feedback = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        stu_words = " ".join(student.split()[j1:j2])
        ref_words = " ".join(reference.split()[i1:i2])

        if tag == "equal":
            highlighted += f"<span style='color:green'>{stu_words} </span>"
        elif tag == "replace":
            highlighted += f"<span style='color:red'>{stu_words} </span>"
            feedback.append(f"Replace '{stu_words}' with '{ref_words}'")
        elif tag == "insert":
            highlighted += f"<span style='color:orange'>{stu_words} </span>"
            feedback.append(f"Extra words: '{stu_words}'")
        elif tag == "delete":
            highlighted += f"<span style='color:blue'>{ref_words} </span>"
            feedback.append(f"Missing: '{ref_words}'")
    return highlighted, feedback

def save_progress(username, task, student_translation, reference, bleu, chrf, ter, edit_distance, points):
    filename = "progress.csv"
    new_entry = pd.DataFrame([{
        "username": username,
        "task": task,
        "student_translation": student_translation,
        "reference_translation": reference,
        "BLEU": bleu,
        "chrF": chrf,
        "TER": ter,
        "Edit_Distance": edit_distance,
        "points": points,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }])

    if os.path.exists(filename):
        df = pd.read_csv(filename)
        df = pd.concat([df, new_entry], ignore_index=True)
    else:
        df = new_entry

    df.to_csv(filename, index=False)

def load_progress():
    if os.path.exists("progress.csv"):
        return pd.read_csv("progress.csv")
    else:
        return pd.DataFrame(columns=[
            "username", "task", "student_translation", "reference_translation",
            "BLEU", "chrF", "TER", "Edit_Distance", "points", "timestamp"
        ])

# -------------------------
# App Interface
# -------------------------
st.set_page_config(page_title="Creative Translation Trainer", layout="wide")
st.title("🌍 Creative Translation Trainer")

menu = ["Student Mode", "Instructor Dashboard"]
choice = st.sidebar.selectbox("Choose Mode", menu)

if choice == "Student Mode":
    username = st.text_input("Enter your name:")
    st.write("💡 Select a task to begin:")

    tasks = ["Idioms", "Headline Translation", "Full Text Translation", "Creative Twist"]
    task = st.selectbox("Task", tasks)

    if username:
        if task == "Idioms":
            idiom = st.text_input("Enter the idiom to translate:")
            reference = st.text_input("Enter the reference translation:")
            student_translation = st.text_area("Your translation:")

            if st.button("Evaluate Idiom"):
                if reference and student_translation:
                    bleu, chrf, ter, edit_distance = evaluate_translation(student_translation, reference)
                    highlighted, fb = highlight_diff(student_translation, reference)
                    st.markdown(highlighted, unsafe_allow_html=True)
                    st.subheader("💡 Feedback:")
                    for f in fb:
                        st.warning(f)
                    st.write(f"BLEU: {bleu}, chrF: {chrf}, TER: {ter}, Edit Distance: {edit_distance}")
                    points = random.randint(10, 20)
                    st.success(f"🎉 You earned {points} points!")
                    save_progress(username, "Idioms", student_translation, reference,
                                  bleu, chrf, ter, edit_distance, points)

        elif task == "Headline Translation":
            reference = st.text_input("Enter the reference translation of the headline:")
            student_translation = st.text_area("Your translation:")

            if st.button("Evaluate Headline"):
                if reference and student_translation:
                    bleu, chrf, ter, edit_distance = evaluate_translation(student_translation, reference)
                    highlighted, fb = highlight_diff(student_translation, reference)
                    st.markdown(highlighted, unsafe_allow_html=True)
                    st.subheader("💡 Feedback:")
                    for f in fb:
                        st.warning(f)
                    st.write(f"BLEU: {bleu}, chrF: {chrf}, TER: {ter}, Edit Distance: {edit_distance}")
                    points = random.randint(15, 25)
                    st.success(f"🔥 You earned {points} points!")
                    save_progress(username, "Headline", student_translation, reference,
                                  bleu, chrf, ter, edit_distance, points)

        elif task == "Full Text Translation":
            reference = st.text_area("Enter the reference full-text translation:")
            student_translation = st.text_area("Your full-text translation:")

            if st.button("Evaluate Full Text"):
                if reference and student_translation:
                    bleu, chrf, ter, edit_distance = evaluate_translation(student_translation, reference)
                    highlighted, fb = highlight_diff(student_translation, reference)
                    st.markdown(highlighted, unsafe_allow_html=True)
                    st.subheader("💡 Feedback:")
                    for f in fb:
                        st.warning(f)
                    st.write(f"BLEU: {bleu}, chrF: {chrf}, TER: {ter}, Edit Distance: {edit_distance}")
                    points = random.randint(20, 30)
                    st.success(f"🏆 You earned {points} points!")
                    save_progress(username, "Full Text", student_translation, reference,
                                  bleu, chrf, ter, edit_distance, points)

        elif task == "Creative Twist":
            creative_options = [
                "Recast the translation in journalistic style",
                "Adapt the idiom to a cultural equivalent",
                "Spot and explain hidden idioms in the text"
            ]
            twist = st.selectbox("Choose a creative task:", creative_options)
            student_translation = st.text_area("Your creative translation/response:")
            reference = st.text_area("Optional reference/notes:")

            if st.button("Submit Creative Twist"):
                if student_translation:
                    points = random.randint(15, 35)
                    st.success(f"✨ Creative brilliance! You earned {points} points!")
                    save_progress(username, f"Creative Twist: {twist}", student_translation, reference,
                                  0, 0, 0, 0, points)

        # -----------------
        # Leaderboard
        # -----------------
        st.subheader("🏆 Leaderboard")
        progress = load_progress()
        if not progress.empty:
            leaderboard = progress.groupby("username")["points"].sum().reset_index()
            leaderboard = leaderboard.sort_values(by="points", ascending=False)
            leaderboard.index = range(1, len(leaderboard) + 1)
            st.table(leaderboard.head(10))
        else:
            st.info("Leaderboard is empty. Start completing tasks to appear here!")

elif choice == "Instructor Dashboard":
    st.header("📑 Instructor Dashboard")
    progress = load_progress()

    if progress.empty:
        st.warning("No student data available yet.")
    else:
        st.dataframe(progress)
        avg_scores = progress.groupby("username")[["BLEU", "chrF", "TER", "Edit_Distance", "points"]].mean()
        st.subheader("Average Scores by Student")
        st.dataframe(avg_scores)
        latest_activity = progress.groupby("username")["timestamp"].max()
        st.subheader("Latest Activity")
        st.dataframe(latest_activity)
