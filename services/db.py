import os
import sqlite3
import pymysql
import pymysql.cursors
from config import Config

def get_connection():
    """
    Returns a database connection based on Config.DB_TYPE.
    If MySQL connection fails, safely falls back to SQLite.
    """
    if Config.DB_TYPE == 'mysql':
        try:
            conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                port=Config.MYSQL_PORT,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
            return conn, 'mysql'
        except Exception as e:
            print(f"[DB Warning] Could not connect to MySQL ({e}). Falling back to SQLite.")
    
    # SQLite connection
    os.makedirs(os.path.dirname(Config.SQLITE_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn, 'sqlite'

def execute_query(sql, params=None, fetchone=False, fetchall=False, commit=False):
    """
    Executes a SQL query with parameter binding compatible with both MySQL (%s) and SQLite (?).
    """
    conn, engine = get_connection()
    try:
        # Convert %s placeholders to ? if running on SQLite
        actual_sql = sql
        if engine == 'sqlite':
            actual_sql = sql.replace('%s', '?')
        
        cursor = conn.cursor()
        cursor.execute(actual_sql, params or ())
        
        result = None
        if fetchone:
            row = cursor.fetchone()
            result = dict(row) if row else None
        elif fetchall:
            rows = cursor.fetchall()
            result = [dict(r) for r in rows]
        elif commit:
            if engine == 'sqlite':
                conn.commit()
            result = cursor.lastrowid
        
        cursor.close()
        return result
    finally:
        conn.close()

def execute_insert(sql, params=None):
    """
    Executes an insert query and returns the newly generated ID.
    """
    return execute_query(sql, params, commit=True)

def execute_update(sql, params=None):
    """
    Executes an update or delete query.
    """
    return execute_query(sql, params, commit=True)

def query_one(sql, params=None):
    return execute_query(sql, params, fetchone=True)

def query_all(sql, params=None):
    return execute_query(sql, params, fetchall=True)

def get_db_status():
    """
    Returns active database engine and connection details for system diagnostics.
    """
    conn, engine = get_connection()
    conn.close()
    return {
        'engine': engine,
        'mysql_configured': Config.DB_TYPE == 'mysql',
        'sqlite_path': Config.SQLITE_DB_PATH
    }
