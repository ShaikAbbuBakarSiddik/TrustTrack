from contextlib import contextmanager
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "trusttrack.db")

app = Flask(__name__)


@contextmanager
def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db():
    with get_db() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS evidence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                ai_system TEXT NOT NULL,
                framework TEXT NOT NULL,
                control TEXT NOT NULL,
                owner TEXT NOT NULL,
                status TEXT NOT NULL,
                risk TEXT NOT NULL,
                evidence_date TEXT NOT NULL,
                artifact_url TEXT,
                notes TEXT,
                created_at TEXT NOT NULL
            );
            """
        )

        count = connection.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
        if count == 0:
            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            connection.executemany(
                """
                INSERT INTO evidence (
                    title, ai_system, framework, control, owner, status, risk,
                    evidence_date, artifact_url, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        "Model card and intended use",
                        "Customer Support Copilot",
                        "EU AI Act",
                        "Technical documentation",
                        "Maya Chen",
                        "Approved",
                        "Medium",
                        "2026-11-28",
                        "https://example.com/model-card",
                        "Documented model purpose, limitations, and operating constraints.",
                        today,
                    ),
                    (
                        "Quarterly access review",
                        "Claims Risk Engine",
                        "ISO 27001",
                        "A.5.18 Access rights",
                        "James Okafor",
                        "Needs review",
                        "High",
                        "2026-12-02",
                        "https://example.com/access-review",
                        "Two service accounts require owner validation.",
                        today,
                    ),
                    (
                        "Fairness test report",
                        "Hiring Assistant",
                        "NIST AI RMF",
                        "MAP 2.3 - Impact assessment",
                        "Priya Shah",
                        "In progress",
                        "High",
                        "2026-12-05",
                        "",
                        "Disparate impact testing is underway across protected groups.",
                        today,
                    ),
                ],
            )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/evidence", methods=["GET"])
def list_evidence():
    search = request.args.get("search", "").strip().lower()
    status = request.args.get("status", "").strip()

    query = "SELECT * FROM evidence WHERE 1 = 1"
    parameters = []

    if search:
        query += """
            AND (
                lower(title) LIKE ?
                OR lower(ai_system) LIKE ?
                OR lower(framework) LIKE ?
                OR lower(control) LIKE ?
                OR lower(owner) LIKE ?
            )
        """
        term = f"%{search}%"
        parameters.extend([term, term, term, term, term])

    if status:
        query += " AND status = ?"
        parameters.append(status)

    query += " ORDER BY evidence_date DESC, id DESC"

    with get_db() as connection:
        rows = connection.execute(query, parameters).fetchall()

    return jsonify([dict(row) for row in rows])


@app.route("/api/evidence", methods=["POST"])
def create_evidence():
    data = request.get_json(silent=True) or {}
    required = ("title", "ai_system", "framework", "control", "owner", "status", "risk", "evidence_date")
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    missing = [
        field for field in required
        if not isinstance(data.get(field), str) or not data[field].strip()
    ]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    if data["status"] not in {"Approved", "Needs review", "In progress"}:
        return jsonify({"error": "Status must be Approved, Needs review, or In progress"}), 400
    if data["risk"] not in {"Low", "Medium", "High"}:
        return jsonify({"error": "Risk must be Low, Medium, or High"}), 400
    try:
        datetime.strptime(data["evidence_date"], "%Y-%m-%d")
    except ValueError:
        return jsonify({"error": "Evidence date must use YYYY-MM-DD format"}), 400

    optional_fields = ("artifact_url", "notes")
    invalid_optional = [
        field for field in optional_fields
        if field in data and not isinstance(data[field], str)
    ]
    if invalid_optional:
        return jsonify({"error": f"Optional fields must be strings: {', '.join(invalid_optional)}"}), 400

    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    values = (
        data["title"].strip(),
        data["ai_system"].strip(),
        data["framework"].strip(),
        data["control"].strip(),
        data["owner"].strip(),
        data["status"].strip(),
        data["risk"].strip(),
        data["evidence_date"].strip(),
        data.get("artifact_url", "").strip(),
        data.get("notes", "").strip(),
        created_at,
    )

    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO evidence (
                title, ai_system, framework, control, owner, status, risk,
                evidence_date, artifact_url, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            values,
        )
        evidence = connection.execute(
            "SELECT * FROM evidence WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()

    return jsonify(dict(evidence)), 201


@app.route("/api/evidence/<int:evidence_id>", methods=["DELETE"])
def delete_evidence(evidence_id):
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM evidence WHERE id = ?", (evidence_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "Evidence record not found"}), 404
    return "", 204


@app.route("/api/dashboard")
def dashboard():
    with get_db() as connection:
        total = connection.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
        approved = connection.execute(
            "SELECT COUNT(*) FROM evidence WHERE status = 'Approved'"
        ).fetchone()[0]
        in_review = connection.execute(
            "SELECT COUNT(*) FROM evidence WHERE status = 'Needs review'"
        ).fetchone()[0]
        high_risk = connection.execute(
            "SELECT COUNT(*) FROM evidence WHERE risk = 'High'"
        ).fetchone()[0]

    return jsonify(
        {
            "total": total,
            "approved": approved,
            "in_review": in_review,
            "high_risk": high_risk,
        }
    )


init_db()


if __name__ == "__main__":
    app.run(debug=True)