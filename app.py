
from flask import Flask, render_template, jsonify, request
import sqlite3

app = Flask(__name__)

DATABASE = "members.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            available INTEGER NOT NULL DEFAULT 0
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM members"
    ).fetchone()[0]

    if count == 0:
        sample_members = [
            ("Sri Varshini", "Team Member", 1),
            ("Swapna", "Team Member", 1),
            ("Pravallika", "Team Member", 0),
            ("Syamala Devi", "Team Member", 1),
            ("Krishna Mohan", "Team Member", 0),
            ("KVG Raghavendra", "Team Member", 1),
            ("Ramya Sree", "Team Member", 0)
        ]

        conn.executemany(
            "INSERT INTO members (name, role, available) VALUES (?, ?, ?)",
            sample_members
        )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/members", methods=["GET"])
def get_members():
    conn = get_db_connection()

    members = conn.execute(
        "SELECT * FROM members ORDER BY id"
    ).fetchall()

    conn.close()

    return jsonify([
        {
            "id": member["id"],
            "name": member["name"],
            "role": member["role"],
            "available": bool(member["available"])
        }
        for member in members
    ])


@app.route("/members/<int:member_id>", methods=["PATCH"])
def update_member(member_id):
    data = request.get_json(silent=True) or {}

    if not isinstance(data.get("available"), bool):
        return jsonify({
            "error": "A boolean availability value is required"
        }), 400

    conn = get_db_connection()

    member = conn.execute(
        "SELECT * FROM members WHERE id = ?",
        (member_id,)
    ).fetchone()

    if member is None:
        conn.close()
        return jsonify({"error": "Member not found"}), 404

    conn.execute(
        "UPDATE members SET available = ? WHERE id = ?",
        (int(data["available"]), member_id)
    )

    conn.commit()

    updated_member = conn.execute(
        "SELECT * FROM members WHERE id = ?",
        (member_id,)
    ).fetchone()

    result = {
        "id": updated_member["id"],
        "name": updated_member["name"],
        "role": updated_member["role"],
        "available": bool(updated_member["available"])
    }

    conn.close()

    return jsonify(result)


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
