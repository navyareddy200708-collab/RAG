import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from config import DB_PATH, DEFAULT_CATEGORIES

class MetadataStorage:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Folders Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS folders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            # Documents Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    folder_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_hash TEXT UNIQUE NOT NULL,
                    file_size INTEGER NOT NULL,
                    page_count INTEGER NOT NULL,
                    chunk_count INTEGER NOT NULL,
                    upload_timestamp TEXT NOT NULL,
                    processing_status TEXT NOT NULL,
                    summary TEXT DEFAULT ''
                )
            """)

            # Research Conversations Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_updated TEXT NOT NULL
                )
            """)

            # Conversation Messages Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    sources TEXT DEFAULT '[]',
                    agent_workflow TEXT DEFAULT '',
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
                )
            """)

            # Settings / Key-Value Store
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

            # Seed default folders if empty
            cursor.execute("SELECT COUNT(*) as cnt FROM folders")
            count = cursor.fetchone()["cnt"]
            if count == 0:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                for cat in DEFAULT_CATEGORIES:
                    cursor.execute(
                        "INSERT OR IGNORE INTO folders (name, created_at) VALUES (?, ?)",
                        (cat, now)
                    )
            conn.commit()

    # --- Folder Operations ---
    def get_folders(self) -> List[str]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM folders ORDER BY name ASC")
            return [row["name"] for row in cursor.fetchall()]

    def add_folder(self, folder_name: str) -> bool:
        clean_name = folder_name.strip()
        if not clean_name:
            return False
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO folders (name, created_at) VALUES (?, ?)",
                    (clean_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def delete_folder(self, folder_name: str) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Move docs in this folder to 'Other Documents'
            cursor.execute("UPDATE documents SET folder_name = 'Other Documents' WHERE folder_name = ?", (folder_name,))
            cursor.execute("DELETE FROM folders WHERE name = ?", (folder_name,))
            conn.commit()
            return True

    # --- Document Operations ---
    def record_document(self, doc_data: Dict[str, Any]) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO documents 
                (filename, folder_name, file_path, file_hash, file_size, page_count, chunk_count, upload_timestamp, processing_status, summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                doc_data["filename"],
                doc_data["folder_name"],
                doc_data["file_path"],
                doc_data["file_hash"],
                doc_data["file_size"],
                doc_data["page_count"],
                doc_data["chunk_count"],
                doc_data.get("upload_timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                doc_data.get("processing_status", "Indexed"),
                doc_data.get("summary", "")
            ))
            conn.commit()
            return cursor.lastrowid

    def get_document_by_hash(self, file_hash: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents WHERE file_hash = ?", (file_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_documents(self, folder_name: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if folder_name and folder_name != "All Folders":
                cursor.execute("SELECT * FROM documents WHERE folder_name = ? ORDER BY id DESC", (folder_name,))
            else:
                cursor.execute("SELECT * FROM documents ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def delete_document(self, doc_id: int) -> Optional[str]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT file_hash, file_path FROM documents WHERE id = ?", (doc_id,))
            row = cursor.fetchone()
            if not row:
                return None
            file_hash = row["file_hash"]
            cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            conn.commit()
            return file_hash

    def update_document_folder(self, doc_id: int, new_folder: str):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE documents SET folder_name = ? WHERE id = ?", (new_folder, doc_id))
            conn.commit()

    # --- Conversation & History Operations ---
    def create_conversation(self, title: str = "New Research Inquiry") -> int:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO conversations (title, created_at, last_updated) VALUES (?, ?, ?)",
                (title, now, now)
            )
            conn.commit()
            return cursor.lastrowid

    def get_conversations(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM conversations ORDER BY last_updated DESC")
            return [dict(row) for row in cursor.fetchall()]

    def add_message(self, conv_id: int, role: str, content: str, sources: List[Dict[str, Any]] = None, agent_workflow: str = ""):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sources_json = json.dumps(sources or [])
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO messages (conversation_id, role, content, sources, agent_workflow, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (conv_id, role, content, sources_json, agent_workflow, now))
            cursor.execute("UPDATE conversations SET last_updated = ? WHERE id = ?", (now, conv_id))
            conn.commit()

    def get_messages(self, conv_id: int) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM messages WHERE conversation_id = ? ORDER BY id ASC", (conv_id,))
            msgs = []
            for row in cursor.fetchall():
                d = dict(row)
                try:
                    d["sources"] = json.loads(d["sources"])
                except Exception:
                    d["sources"] = []
                msgs.append(d)
            return msgs

    def delete_conversation(self, conv_id: int):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
            cursor.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
            conn.commit()

    # --- Settings Operations ---
    def get_setting(self, key: str, default: str = "") -> str:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (key, str(value)))
            conn.commit()

    # --- Stats Aggregation ---
    def get_stats(self) -> Dict[str, Any]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total_docs, COALESCE(SUM(page_count), 0) as total_pages, COALESCE(SUM(chunk_count), 0) as total_chunks FROM documents")
            d_stats = dict(cursor.fetchone())
            cursor.execute("SELECT COUNT(*) as total_convs FROM conversations")
            d_stats["total_convs"] = cursor.fetchone()["total_convs"]
            cursor.execute("SELECT COUNT(*) as total_folders FROM folders")
            d_stats["total_folders"] = cursor.fetchone()["total_folders"]
            return d_stats
