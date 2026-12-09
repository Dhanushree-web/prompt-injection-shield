"""SQLite storage for scan history and results."""
import sqlite3
from pathlib import Path
from datetime import datetime


class Database:
    def __init__(self, path="scan_history.sqlite"):
        self.path = str(Path(path))
        self._initialize()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self):
        with self.connect() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                page_count INTEGER NOT NULL,
                chunk_count INTEGER NOT NULL,
                quarantined_count INTEGER NOT NULL,
                scanned_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                chunk_id TEXT NOT NULL,
                page_number INTEGER NOT NULL,
                original_text TEXT NOT NULL,
                category TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                classification TEXT NOT NULL,
                reason TEXT NOT NULL,
                matched_rule TEXT NOT NULL,
                confidence TEXT NOT NULL,
                FOREIGN KEY(scan_id) REFERENCES scans(id)
            );
            """)

    def create_scan(self, filename, page_count, chunk_count, quarantined_count):
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO scans(filename,page_count,chunk_count,quarantined_count,scanned_at) VALUES(?,?,?,?,?)",
                (filename, page_count, chunk_count, quarantined_count,
                 datetime.now().astimezone().isoformat(timespec="seconds")),
            )
            return cur.lastrowid

    def add_chunk(self, scan_id, chunk_id, page_number, original_text, category,
                  risk_score, classification, reason, matched_rule, confidence):
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO chunks(scan_id,chunk_id,page_number,original_text,category,
                risk_score,classification,reason,matched_rule,confidence)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (scan_id, chunk_id, page_number, original_text, category, risk_score,
                 classification, reason, matched_rule, confidence),
            )

    def get_scans(self, limit=50):
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT * FROM scans ORDER BY id DESC LIMIT ?", (limit,)
            )]

    def get_scan(self, scan_id):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM scans WHERE id=?", (scan_id,)).fetchone()
            return dict(row) if row else None

    def get_chunks(self, scan_id):
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT * FROM chunks WHERE scan_id=? ORDER BY id", (scan_id,)
            )]

    def stats(self):
        with self.connect() as conn:
            scans = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
            chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
            threats = conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE classification!='Safe'"
            ).fetchone()[0]
            quarantined = conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE classification!='Safe'"
            ).fetchone()[0]
            safe = conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE classification='Safe'"
            ).fetchone()[0]
        return {
            "total_pdfs": scans,
            "total_chunks": chunks,
            "threats": threats,
            "quarantined": quarantined,
            "safe": safe,
        }
