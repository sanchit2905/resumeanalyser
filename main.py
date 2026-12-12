"""Resume Analyser · original project credit: Ayesha Khurana."""

import hashlib
import hmac
import os
from pathlib import Path
import random

import plotly.express as px
import pymysql
import streamlit as st

from analyser import analyse, read_pdf, TRACKS
import courses
import storage


def admin():
    user = os.getenv("ADMIN_USER")
    password = os.getenv("ADMIN_PASSWORD")
    if not (storage.configured() and user and password):
        st.info("Configure database and admin environment variables to enable reports.")
        return
    with st.form("login"):
        login = st.text_input("Username")
        secret = st.text_input("Password", type="password")
        if not st.form_submit_button("View reports"):
            return
    if not (
        hmac.compare_digest(login.encode(), user.encode())
        and hmac.compare_digest(secret.encode(), password.encode())
    ):
        st.error("Invalid credentials.")
        return
    try:
        frame = storage.records()
    except pymysql.err.ProgrammingError:
        st.info("Check the database setup and save a report first.")
        return
    if frame.empty:
        st.info("No reports saved.")
        return
    st.dataframe(frame)
    st.download_button(
        "Download CSV",
        storage.export_csv(frame),
        "reports.csv",
        "text/csv",
        on_click="ignore",
    )
    for field in ("level", "resume_score"):
        counts = frame[field].value_counts().reset_index(name="count")
        st.plotly_chart(
            px.pie(
                counts,
                names=field,
                values="count",
                title=field.replace("_", " ").title(),
            )
        )


def review(data):
    try:
        text, pages = read_pdf(data)
        result = analyse(text)
    except Exception:
        st.warning("Use an unlocked, text-based PDF up to 5 MB and ten pages.")
        return
    key = hashlib.sha256(data).hexdigest()
    level = "Fresher" if pages == 1 else "Intermediate" if pages == 2 else "Experienced"
    st.subheader("Resume details")
    st.caption(
        f"{pages} page(s) · {level} is a page-count label only. Check extracted fields."
    )
    name = st.text_input("Name", result["name"], key="name" + key, max_chars=100)
    email = st.text_input(
        "Email", result["email"][:255], key="email" + key, max_chars=255
    )
    st.text("Phone · " + (result["phone"] or "No match"))
    st.text("Skills · " + (", ".join(result["skills"]) or "No matches"))
    score = sum(result["points"].values())
    st.metric("Section checklist", f"{score} / 100")
    st.progress(score)
    for section, points in result["points"].items():
        st.write(
            f"{section} · +{points}" if points else f"{section} · heading not detected"
        )
    suggestions, selected = [], []
    if result["track"]:
        track = result["track"]
        _, suggestions, catalogue = TRACKS[track]
        st.subheader(track)
        st.write("Skills to explore · " + ", ".join(suggestions))
        count = st.slider("Courses", 1, len(catalogue), 4)
        for title, url in random.Random(key).sample(catalogue, count):
            st.markdown(f"[{title}]({url})")
            selected.append(title)
    if storage.configured():
        st.caption(
            "Saving stores name, email, checklist score, page count, label, skills, suggestions, courses and time in MySQL."
        )
        if st.button("Save my report", key="save" + key):
            storage.save(
                name,
                email,
                score,
                pages,
                level,
                result["skills"],
                suggestions,
                selected,
            )
            st.success("Report saved.")
    else:
        st.caption("Database disabled. No report will be saved.")
    rng = random.Random(key)
    st.markdown(
        f"[Resume tips]({rng.choice(courses.resume_videos)}) · "
        f"[Interview preparation]({rng.choice(courses.interview_videos)})"
    )


def main():
    st.title("Resume Analyser")
    st.image(str(Path(__file__).with_name("image.png")), width=420)
    st.caption("Original project credit · Ayesha Khurana")
    try:
        if st.sidebar.radio("View", ["User", "Admin"]) == "Admin":
            admin()
        else:
            pdf = st.file_uploader("Choose a trusted PDF", type=["pdf"])
            if pdf is not None:
                review(pdf.getvalue())
    except (pymysql.MySQLError, ValueError):
        st.error(
            "Unable to complete the database operation. Check the database settings."
        )


if __name__ == "__main__":
    main()
