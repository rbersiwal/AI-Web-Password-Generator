import os
import sqlite3

from flask import current_app, g


def _sqlite_path(url):
    if url.startswith("sqlite:///"):
        return url.replace("sqlite:///", "", 1)
    return url

def get_db():
    if "db" not in g:
        url = current_app.config["DATABASE"]
        if url.startswith(("mysql://", "mysql+pymysql://")):
            from urllib.parse import urlparse

            import pymysql
            parsed = urlparse(url.replace("mysql+pymysql://", "mysql://", 1))
            conn = pymysql.connect(host=parsed.hostname, port=parsed.port or 3306,
                user=parsed.username, password=parsed.password, database=parsed.path.lstrip("/"),
                cursorclass=pymysql.cursors.DictCursor, autocommit=False)
            # Adapt SQLite-style placeholders for MySQL.
            class MySQLAdapter:
                def __init__(self, connection): self.connection = connection
                def execute(self, sql, params=()):
                    sql = sql.replace("?", "%s")
                    cur = self.connection.cursor()
                    cur.execute(sql, params)
                    return cur
                def commit(self): self.connection.commit()
                def rollback(self): self.connection.rollback()
                def close(self): self.connection.close()
            g.db = MySQLAdapter(conn)
        else:
            path = _sqlite_path(url)
            if path != ":memory:":
                os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            conn = sqlite3.connect(path)
            conn.row_factory = sqlite3.Row
            g.db = conn
    return g.db

def close_db(_=None):
    db = g.pop("db", None)
    if db is not None: db.close()

def init_db():
    db = get_db()
    is_mysql = current_app.config["DATABASE"].startswith(("mysql://", "mysql+pymysql://"))
    if is_mysql:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(80) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS saved_passwords (
            id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, label VARCHAR(80) NOT NULL,
            encrypted_password TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")
    else:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS saved_passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, label TEXT NOT NULL,
            encrypted_password TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")
    db.commit()
