from flask import Flask
from backend.routes import register_routes
from backend.db import init_db

app = Flask(__name__)
SESSIONS = {}

init_db()
register_routes(app, SESSIONS)

if __name__ == "__main__":
    app.run(debug=True)
