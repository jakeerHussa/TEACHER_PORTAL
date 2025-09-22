from datetime import datetime

def validate_marks(m):
    return str(m).isdigit() and 0 <= int(m) <= 100

def calculate_new_marks(existing, new):
    return existing + new

def is_logged_in(request, sessions):
    session_id = request.cookies.get("session_id")
    return session_id in sessions

def log_action(cursor, teacher, name, subject, action, old, new):
    cursor.execute(
        "INSERT INTO audit_log (teacher, student_name, subject, action, old_value, new_value, timestamp) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (teacher, name, subject, action, old, new, datetime.now().isoformat())
    )
