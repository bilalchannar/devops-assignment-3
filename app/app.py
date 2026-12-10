"""Simple notes web application (Flask + MySQL).

Used for the COMSATS CSC336 DevOps assignment: a small web app backed by
a database server, containerised with Docker and deployed via Jenkins.
"""
import os

import pymysql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "devops123"),
    "database": os.environ.get("DB_NAME", "notesdb"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def init_db():
    """Create the notes table if it does not exist yet.

    Retries the connection: on first boot the MySQL container may
    still be initialising when the app container starts.
    """
    import time

    last_exc = None
    for _ in range(30):
        try:
            conn = get_connection()
            break
        except Exception as exc:  # noqa: BLE001 - retry until DB is ready
            last_exc = exc
            time.sleep(2)
    else:
        raise last_exc
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
    finally:
        conn.close()


@app.route("/")
def index():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, content FROM notes ORDER BY id DESC")
            notes = cur.fetchall()
    finally:
        conn.close()
    return render_template("index.html", notes=notes)


@app.route("/add", methods=["POST"])
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if title:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO notes (title, content) VALUES (%s, %s)",
                    (title, content),
                )
        finally:
            conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    try:
        conn = get_connection()
        conn.close()
        return "OK", 200
    except Exception as exc:  # noqa: BLE001 - health endpoint reports DB state
        return f"DB unavailable: {exc}", 503


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
