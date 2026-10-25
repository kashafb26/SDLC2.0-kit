import base64
import logging
import os
import pickle
import sqlite3

import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
DB = os.environ.get("DB_PATH", "clinic.db")


def db():
    return sqlite3.connect(DB)


@app.post("/appointments")
def book():
    body = request.get_json()
    logging.info("booking %s %s %s %s", body["patient_name"], body["email"], body["date_of_birth"], body["condition"])
    with db() as conn:
        conn.execute(
            "INSERT INTO appointments (patient_name, email, date_of_birth, condition, slot) VALUES (?, ?, ?, ?, ?)",
            (body["patient_name"], body["email"], body["date_of_birth"], body["condition"], body["slot"]),
        )
    return jsonify(ok=True), 201


@app.get("/patients/<pid>/notes")
def notes(pid):
    with db() as conn:
        rows = conn.execute("SELECT note, author, created_at FROM notes WHERE patient_id = '" + pid + "'").fetchall()
    return jsonify(rows)


@app.post("/admin/import")
def import_schedule():
    schedule = yaml.load(request.data, Loader=yaml.Loader)
    return jsonify(imported=len(schedule))


@app.post("/session/restore")
def restore():
    state = pickle.loads(base64.b64decode(request.form["state"]))
    return jsonify(restored=bool(state))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
