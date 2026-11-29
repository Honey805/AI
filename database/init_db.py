"""
Database Initialization Script for Navratri AI Stylist.
Creates tables in MySQL (if configured) or SQLite, then populates initial seed data.
"""
import os
import re
import sys

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from config import Config
from services.db import get_connection
from database.seed_data import run_seed

def adapt_sql_for_sqlite(sql_content):
    """
    Translates MySQL schema definitions into clean SQLite DDL.
    """
    # Remove AUTO_INCREMENT -> AUTOINCREMENT
    s = re.sub(r'INTEGER\s+PRIMARY\s+KEY\s+AUTO_INCREMENT', 'INTEGER PRIMARY KEY AUTOINCREMENT', sql_content, flags=re.IGNORECASE)
    # Remove ON UPDATE CURRENT_TIMESTAMP
    s = re.sub(r'ON\s+UPDATE\s+CURRENT_TIMESTAMP', '', s, flags=re.IGNORECASE)
    # Convert TINYINT(1) to INTEGER
    s = re.sub(r'TINYINT\(1\)', 'INTEGER', s, flags=re.IGNORECASE)
    # Convert VARCHAR(N) to TEXT or standard VARCHAR
    # SQLite supports VARCHAR, but AUTOINCREMENT requires INTEGER PRIMARY KEY
    return s

def init_database():
    schema_file = os.path.join(os.path.dirname(__file__), 'schema.sql')
    if not os.path.exists(schema_file):
        raise FileNotFoundError(f"Schema file not found at {schema_file}")
    
    with open(schema_file, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn, engine = get_connection()
    print(f"Initializing database using engine: {engine.upper()}")

    try:
        cursor = conn.cursor()
        if engine == 'sqlite':
            adapted_sql = adapt_sql_for_sqlite(schema_sql)
            # SQLite executescript
            conn.executescript(adapted_sql)
            conn.commit()
        else:
            # MySQL: split statements by semicolon
            statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
            for stmt in statements:
                cursor.execute(stmt)
        cursor.close()
        print("Database schema successfully applied.")
    finally:
        conn.close()

    # Run seed script
    run_seed()
    print("Database initialization and seeding completed successfully!")

if __name__ == '__main__':
    init_database()
