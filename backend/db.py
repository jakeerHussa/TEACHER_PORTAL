import sqlite3
from passlib.hash import pbkdf2_sha256

def init_db():
    conn = sqlite3.connect('portal.db', timeout=10)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        subject TEXT,
        marks INTEGER,
        UNIQUE(name, subject)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher TEXT,
        student_name TEXT,
        subject TEXT,
        action TEXT,
        old_value INTEGER,
        new_value INTEGER,
        timestamp TEXT
    )''')

    #Default teacher
    #username = teacher
    #password = teacher123
    c.execute("SELECT * FROM teachers WHERE username = ?", ("teacher",))
    if not c.fetchone():
        hashed = pbkdf2_sha256.hash("teacher123")
        c.execute("INSERT INTO teachers (username, password) VALUES (?, ?)", ("teacher", hashed))

    conn.commit()
    conn.close()
