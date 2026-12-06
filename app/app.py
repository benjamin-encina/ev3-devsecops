import sqlite3

from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

DB = "/tmp/users.db"
app = Flask(__name__)
metrics = PrometheusMetrics(app)


def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, email TEXT, password TEXT)")
    conn.executemany("INSERT OR IGNORE INTO users VALUES (?,?,?,?)", [
        (1, "arturo", "arturo@example.com", "demo-arturo"),
        (2, "natalia", "natalia@example.com", "demo-natalia"),
    ])
    conn.commit()
    conn.close()


def get_user_info(username):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    # VULNERABILIDAD: inyeccion SQL
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    result = cursor.fetchall()
    conn.close()
    return result


@app.route("/")
def index():
    return '<form action="/user"><input name="username" value="arturo"><button>Buscar</button></form><a href="/user?username=arturo">arturo</a>'


@app.route("/user")
def user():
    return jsonify(get_user_info(request.args.get("username", "")))


init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
