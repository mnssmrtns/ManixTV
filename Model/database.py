import sqlite3
import os

DB_DIR = os.path.dirname(os.path.abspath(__file__))


class Database:
    def __init__(self, db_name: str):
        self.db_path = os.path.join(DB_DIR, db_name)
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        return self

    def execute(self, query: str, params: tuple = ()):
        self.connect()
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor

    def fetchall(self, query: str, params: tuple = ()):
        self.connect()
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        self.close()
        return [dict(row) for row in rows]

    def fetchone(self, query: str, params: tuple = ()):
        self.connect()
        self.cursor.execute(query, params)
        row = self.cursor.fetchone()
        self.close()
        return dict(row) if row else None

    def insert(self, query: str, params: tuple = ()):
        cur = self.execute(query, params)
        last_id = cur.lastrowid
        self.close()
        return last_id

    def update_delete(self, query: str, params: tuple = ()):
        self.execute(query, params)
        self.close()

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None
