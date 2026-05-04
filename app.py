from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB = os.path.join(os.path.dirname(__file__), "database.db")


def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                title     TEXT    NOT NULL,
                done      INTEGER DEFAULT 0,
                created   TEXT    DEFAULT (datetime('now','localtime'))
            )
        """)


@app.route("/")
def index():
    db = get_db()
    tasks = db.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    total   = len(tasks)
    done    = sum(1 for t in tasks if t["done"])
    pending = total - done
    return render_template("index.html", tasks=tasks,
                           total=total, done=done, pending=pending)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if title:
        with get_db() as db:
            db.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>")
def toggle(task_id):
    with get_db() as db:
        db.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
def delete(task_id):
    with get_db() as db:
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for("index"))


@app.route("/clear-done")
def clear_done():
    with get_db() as db:
        db.execute("DELETE FROM tasks WHERE done = 1")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
