import sqlite3
import json

from pathlib import Path


DB_PATH = Path("data/flow_speech.db")


def get_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(str(DB_PATH))


def init_db():

    with get_connection() as conn:

        conn.execute("""

            CREATE TABLE IF NOT EXISTS sessions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                filename TEXT,

                transcript TEXT,

                language TEXT,

                summary TEXT,

                analysis_json TEXT,

                created_at TEXT

            )

        """)

        conn.commit()


def save_session(analysis):

    init_db()

    with get_connection() as conn:

        conn.execute("""

            INSERT INTO sessions (

                filename,
                transcript,
                language,
                summary,
                analysis_json,
                created_at

            )

            VALUES (?, ?, ?, ?, ?, ?)

        """, (

            analysis.get("filename", ""),

            analysis.get("transcript", ""),

            str(analysis.get("language", "")),

            analysis.get("summary", ""),

            json.dumps(
                analysis,
                ensure_ascii=False,
                default=str
            ),

            analysis.get("created_at", "")

        ))

        conn.commit()


def get_all_sessions():

    init_db()

    with get_connection() as conn:

        cursor = conn.execute("""

            SELECT
                id,
                filename,
                transcript,
                language,
                summary,
                created_at

            FROM sessions

            ORDER BY id DESC

        """)

        rows = cursor.fetchall()

    return rows


def get_session(session_id):

    init_db()

    with get_connection() as conn:

        cursor = conn.execute("""

            SELECT analysis_json

            FROM sessions

            WHERE id = ?

        """, (session_id,))

        row = cursor.fetchone()

    if row:
        return json.loads(row[0])

    return None