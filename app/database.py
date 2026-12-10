import sqlite3
from pathlib import Path
from werkzeug.security import check_password_hash, generate_password_hash

DB_PATH = Path("db/cleancity_ai.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_type TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                camera_id TEXT NOT NULL,
                location TEXT NOT NULL,
                confidence REAL NOT NULL,
                evidence_path TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                admin_remarks TEXT
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS cameras (
                camera_id TEXT PRIMARY KEY,
                camera_name TEXT NOT NULL,
                location TEXT NOT NULL,
                camera_status TEXT NOT NULL DEFAULT 'Active'
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS public_reports (
                report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                image_path TEXT,
                report_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Admin'
            )
            """
        )

        conn.commit()


def upsert_camera(
    camera_id: str,
    camera_name: str,
    location: str,
    camera_status: str = "Active",
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO cameras (camera_id, camera_name, location, camera_status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(camera_id) DO UPDATE SET
                camera_name = excluded.camera_name,
                location = excluded.location,
                camera_status = excluded.camera_status
            """,
            (camera_id, camera_name, location, camera_status),
        )
        conn.commit()


def add_incident(
    incident_type: str,
    date: str,
    time: str,
    camera_id: str,
    location: str,
    confidence: float,
    evidence_path: str = "",
    status: str = "Pending",
    admin_remarks: str = "",
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO incidents (
                incident_type, date, time, camera_id, location,
                confidence, evidence_path, status, admin_remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident_type,
                date,
                time,
                camera_id,
                location,
                confidence,
                evidence_path,
                status,
                admin_remarks,
            ),
        )
        conn.commit()
        return cursor.lastrowid


def fetch_incidents() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY incident_id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def update_incident_status(
    incident_id: int,
    status: str,
    admin_remarks: str = "",
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE incidents
            SET status = ?, admin_remarks = ?
            WHERE incident_id = ?
            """,
            (status, admin_remarks, incident_id),
        )
        conn.commit()


def add_public_report(
    location: str,
    description: str,
    report_date: str,
    image_path: str = "",
    status: str = "Pending",
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO public_reports (location, description, image_path, report_date, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (location, description, image_path, report_date, status),
        )
        conn.commit()
        return cursor.lastrowid


def fetch_public_reports() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM public_reports ORDER BY report_id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def create_default_admin(username: str = "admin", password: str = "admin123") -> None:
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT admin_id FROM admins WHERE username = ?", (username,)
        ).fetchone()
        if not existing:
            conn.execute(
                "INSERT INTO admins (username, password_hash, role) VALUES (?, ?, ?)",
                (username, generate_password_hash(password), "Admin"),
            )
            conn.commit()


def verify_admin(username: str, password: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM admins WHERE username = ?", (username,)
        ).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            return dict(row)
        return None


def update_public_report_status(report_id: int, status: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE public_reports SET status = ? WHERE report_id = ?",
            (status, report_id),
        )
        conn.commit()


if __name__ == "__main__":
    init_db()
    create_default_admin()
    upsert_camera("CAM-01", "Main Road Cam", "Public Road Zone", "Active")
    inc_id = add_incident(
        incident_type="Suspected Littering",
        date="2026-12-09",
        time="18:48:00",
        camera_id="CAM-01",
        location="Public Road Zone",
        confidence=0.86,
        evidence_path="evidence/sample.jpg",
    )
    print(f"Database ready. Inserted test incident #{inc_id}:")
    for item in fetch_incidents():
        print(item)