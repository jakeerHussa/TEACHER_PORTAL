from flask import request, redirect, render_template, make_response, jsonify
import sqlite3
import uuid
import html
from passlib.hash import pbkdf2_sha256

from backend.utils import validate_marks, calculate_new_marks, is_logged_in, log_action

def register_routes(app, sessions):

    @app.route("/", methods=["GET", "POST"])
    def login():
        error = None

        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]

            conn = sqlite3.connect('portal.db', timeout=10)
            c = conn.cursor()
            c.execute("SELECT password FROM teachers WHERE username = ?", (username,))
            row = c.fetchone()
            conn.close()

            if row and pbkdf2_sha256.verify(password, row[0]):
                session_id = str(uuid.uuid4())
                sessions[session_id] = username
                resp = make_response(redirect("/home"))
                resp.set_cookie("session_id", session_id, httponly=True)
                return resp
            error = "Invalid username or password"

        return render_template("login.html", error=error)

    @app.route("/home")
    def home():
        if not is_logged_in(request, sessions):
            return redirect("/")

        conn = sqlite3.connect('portal.db', timeout=10)
        c = conn.cursor()
        c.execute("SELECT id, name, subject, marks FROM students")
        students = c.fetchall()
        conn.close()

        return render_template("home.html", students=students)

    @app.route("/update_student/<int:id>", methods=["PUT"])
    def update_student(id):
        if not is_logged_in(request, sessions):
            return "Unauthorized", 401

        try:
            data = request.get_json()
            marks = data.get("marks", "")
            if not validate_marks(marks):
                return "Invalid marks", 400

            marks = int(marks)
            conn = sqlite3.connect('portal.db', timeout=10)
            c = conn.cursor()
            c.execute("SELECT name, subject, marks FROM students WHERE id = ?", (id,))
            row = c.fetchone()
            if not row:
                return "Student not found", 404

            c.execute("UPDATE students SET marks = ? WHERE id = ?", (marks, id))
            log_action(c, sessions[request.cookies.get("session_id")], row[0], row[1], "update", row[2], marks)
            conn.commit()
            conn.close()
            return "Updated", 200
        except Exception as e:
            return f"Internal Server Error: {str(e)}", 500

    @app.route("/delete_student/<int:id>", methods=["DELETE"])
    def delete_student(id):
        if not is_logged_in(request, sessions):
            return "Unauthorized", 401

        try:
            conn = sqlite3.connect('portal.db', timeout=10)
            c = conn.cursor()
            c.execute("SELECT name, subject, marks FROM students WHERE id = ?", (id,))
            row = c.fetchone()
            if row:
                log_action(c, sessions[request.cookies.get("session_id")], row[0], row[1], "delete", row[2], None)
                c.execute("DELETE FROM students WHERE id = ?", (id,))
                conn.commit()
            conn.close()
            return "Deleted", 200
        except Exception as e:
            return f"Internal Server Error: {str(e)}", 500

    @app.route("/add_student", methods=["POST"])
    def add_student():
        if not is_logged_in(request, sessions):
            return "Unauthorized", 401

        try:
            data = request.get_json()
            name = html.escape(data.get("name", "").strip())
            subject = html.escape(data.get("subject", "").strip())
            marks = data.get("marks", "")

            if not (name and subject and validate_marks(marks)):
                return "Invalid input", 400

            marks = int(marks)
            conn = sqlite3.connect('portal.db', timeout=10)
            c = conn.cursor()
            c.execute("SELECT marks FROM students WHERE name = ? AND subject = ?", (name, subject))
            row = c.fetchone()

            if row:
                new_marks = calculate_new_marks(row[0], marks)
                if new_marks > 100:
                    return "Total marks cannot exceed 100", 400
                c.execute("UPDATE students SET marks = ? WHERE name = ? AND subject = ?", (new_marks, name, subject))
                log_action(c, sessions[request.cookies.get("session_id")], name, subject, "merge", row[0], new_marks)
            else:
                c.execute("INSERT INTO students (name, subject, marks) VALUES (?, ?, ?)", (name, subject, marks))
                log_action(c, sessions[request.cookies.get("session_id")], name, subject, "add", None, marks)

            conn.commit()
            conn.close()
            return "OK", 200
        except Exception as e:
            return f"Internal Server Error: {str(e)}", 500

    @app.route("/logout")
    def logout():
        session_id = request.cookies.get("session_id")
        if session_id in sessions:
            del sessions[session_id]
        resp = make_response(redirect("/"))
        resp.set_cookie("session_id", "", expires=0)
        return resp
