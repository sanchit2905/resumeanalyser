"""Optional persistence. Each operation owns a short-lived connection."""

import os

import pandas as pd
import pymysql


def configured():
    return all(os.getenv(k) for k in ("DB_USER", "DB_PASSWORD", "DB_NAME"))


def connect():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        unix_socket=os.getenv("DB_SOCKET") or None,
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        connect_timeout=5,
    )


def save(name, email, score, pages, level, skills, suggested, courses):
    with connect() as db, db.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS user_data (
            id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255), email VARCHAR(255),
            resume_score INT, timestamp DATETIME, page_no INT, level VARCHAR(50),
            skills TEXT, rskills TEXT, rcourses TEXT)"""
        )
        cur.execute(
            """INSERT INTO user_data
            (name,email,resume_score,timestamp,page_no,level,skills,rskills,rcourses)
            VALUES (%s,%s,%s,UTC_TIMESTAMP(),%s,%s,%s,%s,%s)""",
            (
                name,
                email,
                score,
                pages,
                level,
                ", ".join(skills),
                ", ".join(suggested),
                ", ".join(courses),
            ),
        )
        db.commit()


def records():
    with connect() as db, db.cursor(pymysql.cursors.DictCursor) as cur:
        cur.execute("SELECT * FROM user_data ORDER BY id DESC")
        return pd.DataFrame(cur.fetchall())


def export_csv(frame):
    def escape(value):
        if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + value
        return value

    return frame.map(escape).to_csv(index=False).encode("utf-8")
