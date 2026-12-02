import logging
import os
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from flask import Flask, g, jsonify, render_template, request


BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("DATABASE_PATH", BASE_DIR / "instance" / "opportunities.db"))
FIELDS = (
    "title",
    "description",
    "research_area",
    "faculty_name",
    "department",
    "required_skills",
    "available_positions",
    "application_deadline",
    "status",
)
REQUIRED_FIELDS = FIELDS[:-1]


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["DATABASE"] = DATABASE
    app.logger.setLevel(logging.INFO)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(app.config["DATABASE"]) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                research_area TEXT NOT NULL,
                faculty_name TEXT NOT NULL,
                department TEXT NOT NULL,
                required_skills TEXT NOT NULL,
                available_positions INTEGER NOT NULL CHECK (available_positions > 0),
                application_deadline TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('Open', 'Closed'))
            )
            """
        )

    @app.teardown_appcontext
    def close_database(_error: BaseException | None = None) -> None:
        connection = g.pop("database", None)
        if connection is not None:
            connection.close()

    @app.errorhandler(sqlite3.Error)
    def database_error(error: sqlite3.Error) -> tuple[Any, int]:
        app.logger.exception("Database operation failed: %s", error)
        return jsonify({"error": "A database error occurred. Please try again."}), 500

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.get("/api/opportunities")
    def get_opportunities() -> Any:
        rows = get_database().execute(
            "SELECT * FROM opportunities ORDER BY id DESC"
        ).fetchall()
        return jsonify([dict(row) for row in rows]), 200

    @app.post("/api/opportunities")
    def create_opportunity() -> Any:
        payload, error = read_payload()
        if error:
            return error
        validated, error = validate_opportunity(payload, partial=False)
        if error:
            return error

        if "status" not in validated:
            validated["status"] = "Open"
        columns = tuple(validated)
        placeholders = ", ".join("?" for _ in columns)
        cursor = get_database().execute(
            f"INSERT INTO opportunities ({', '.join(columns)}) VALUES ({placeholders})",
            tuple(validated[column] for column in columns),
        )
        get_database().commit()
        row = get_database().execute(
            "SELECT * FROM opportunities WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return jsonify(dict(row)), 201

    @app.get("/api/opportunities/<int:opportunity_id>")
    def get_opportunity(opportunity_id: int) -> Any:
        row = get_database().execute(
            "SELECT * FROM opportunities WHERE id = ?", (opportunity_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "Research opportunity not found."}), 404
        return jsonify(dict(row)), 200

    @app.put("/api/opportunities/<int:opportunity_id>")
    def update_opportunity(opportunity_id: int) -> Any:
        connection = get_database()
        existing = connection.execute(
            "SELECT * FROM opportunities WHERE id = ?", (opportunity_id,)
        ).fetchone()
        if existing is None:
            return jsonify({"error": "Research opportunity not found."}), 404

        payload, error = read_payload()
        if error:
            return error
        validated, error = validate_opportunity(payload, partial=True)
        if error:
            return error
        updated = dict(existing)
        updated.update(validated)
        updated, error = validate_opportunity(updated, partial=False)
        if error:
            return error

        connection.execute(
            """
            UPDATE opportunities
            SET title = ?, description = ?, research_area = ?, faculty_name = ?,
                department = ?, required_skills = ?, available_positions = ?,
                application_deadline = ?, status = ?
            WHERE id = ?
            """,
            tuple(updated[field] for field in FIELDS) + (opportunity_id,),
        )
        connection.commit()
        row = connection.execute(
            "SELECT * FROM opportunities WHERE id = ?", (opportunity_id,)
        ).fetchone()
        return jsonify(dict(row)), 200

    @app.delete("/api/opportunities/<int:opportunity_id>")
    def delete_opportunity(opportunity_id: int) -> Any:
        connection = get_database()
        cursor = connection.execute(
            "DELETE FROM opportunities WHERE id = ?", (opportunity_id,)
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Research opportunity not found."}), 404
        connection.commit()
        return jsonify({"message": "Research opportunity deleted successfully."}), 200

    return app


def get_database() -> sqlite3.Connection:
    if "database" not in g:
        connection = sqlite3.connect(current_database_path())
        connection.row_factory = sqlite3.Row
        g.database = connection
    return g.database


def current_database_path() -> str:
    from flask import current_app

    return str(current_app.config["DATABASE"])


def read_payload() -> tuple[dict[str, Any], tuple[Any, int] | None]:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return {}, (jsonify({"error": "Request body must be a JSON object."}), 400)
    return payload, None


def validate_opportunity(
    payload: dict[str, Any], partial: bool
) -> tuple[dict[str, Any], tuple[Any, int] | None]:
    allowed = set(FIELDS)
    unknown = set(payload) - allowed - {"id"}
    if unknown:
        return {}, (
            jsonify({"error": f"Unknown field(s): {', '.join(sorted(unknown))}."}),
            400,
        )
    if not partial:
        missing = [field for field in REQUIRED_FIELDS if field not in payload]
        if missing:
            return {}, (
                jsonify({"error": f"Missing required field(s): {', '.join(missing)}."}),
                400,
            )

    values = {field: payload[field] for field in payload if field in allowed}
    for field, value in values.items():
        if field == "available_positions":
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                return {}, (
                    jsonify({"error": "available_positions must be a positive whole number."}),
                    400,
                )
        elif not isinstance(value, str) or not value.strip():
            return {}, (
                jsonify({"error": f"{field} must be a non-empty text value."}),
                400,
            )
        else:
            values[field] = value.strip()

    deadline = values.get("application_deadline")
    if deadline:
        try:
            date.fromisoformat(deadline)
        except ValueError:
            return {}, (
                jsonify({"error": "application_deadline must use YYYY-MM-DD format."}),
                400,
            )

    if "status" in values and values["status"] not in {"Open", "Closed"}:
        return {}, (
            jsonify({"error": "status must be either Open or Closed."}),
            400,
        )
    return values, None


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
