from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
import os

app = Flask(__name__)
DATABASE = "attendance.db"

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS attendance (id INTEGER PRIMARY KEY, student TEXT)")
        db.commit()

# Initialize DB when the module is loaded
init_db()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        db = get_db()
        db.execute("INSERT INTO students (name) VALUES (?)", (name,))
        db.commit()
        return redirect(url_for("index"))
    return render_template("add_student.html")

@app.route("/mark_attendance", methods=["GET", "POST"])
def mark_attendance():
    db = get_db()
    if request.method == "POST":
        student = request.form["student"]
        db.execute("INSERT INTO attendance (student) VALUES (?)", (student,))
        db.commit()
        return redirect(url_for("mark_attendance"))
    
    students = db.execute("SELECT name FROM students").fetchall()
    return render_template("mark_student.html", students=students)

if __name__ == "__main__":
    app.run(debug=True)
