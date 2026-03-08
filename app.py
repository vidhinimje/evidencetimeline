from flask import Flask, render_template, request, jsonify
import sqlite3
import csv
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create database
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS evidence(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        event TEXT,
        type TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

# Upload CSV
@app.route("/upload", methods=["POST"])
def upload_file():

    file = request.files["file"]
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    with open(filepath, "r") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            timestamp = row["timestamp"]
            event = row["event"]
            event_type = row["type"]

            cur.execute("""
            INSERT INTO evidence(timestamp,event,type)
            VALUES (?,?,?)
            """,(timestamp,event,event_type))

    conn.commit()
    conn.close()

    return "File Uploaded Successfully"

# Get events
@app.route("/events")
def get_events():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT timestamp,event,type FROM evidence ORDER BY timestamp")
    rows = cur.fetchall()

    conn.close()

    data = []

    for r in rows:
        data.append({
            "timestamp": r[0],
            "event": r[1],
            "type": r[2]
        })

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)