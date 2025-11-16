import sqlite3
import os
from sqlite3 import Row

# Absolute path to DB in the same folder as dbhelper.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "school.db")

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = Row
    return conn

# Initialize database
def init_db():
    os.makedirs(BASE_DIR, exist_ok=True)  # Ensure db folder exists
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            idno TEXT PRIMARY KEY,
            lastname TEXT NOT NULL,
            firstname TEXT NOT NULL,
            course TEXT NOT NULL,
            level TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Fetch all records sorted by idno
def getall(table: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table} ORDER BY CAST(idno AS INTEGER) ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

# Fetch specific record(s)
def getrecord(table: str, **kwargs):
    keys = list(kwargs.keys())
    vals = list(kwargs.values())
    flds = [f"{k}=?" for k in keys]
    sql = f"SELECT * FROM {table} WHERE {' AND '.join(flds)}"
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, vals)
    rows = cursor.fetchall()
    conn.close()
    return rows

# Add record
def addrecord(table: str, **kwargs):
    keys = list(kwargs.keys())
    vals = list(kwargs.values())
    fields = ", ".join(keys)
    placeholders = ", ".join("?" * len(keys))
    sql = f"INSERT INTO {table} ({fields}) VALUES ({placeholders})"
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, vals)
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return False  # ID already exists
    conn.close()
    return True

# Update record
def updaterecord(table: str, **kwargs):
    keys = list(kwargs.keys())
    vals = list(kwargs.values())
    if len(keys) < 2:
        return False

    identifier_key = keys[0]
    identifier_val = vals[0]
    update_keys = keys[1:]
    update_vals = vals[1:]
    set_clause = ", ".join([f"{k}=?" for k in update_keys])
    sql = f"UPDATE {table} SET {set_clause} WHERE {identifier_key}=?"
    all_vals = update_vals + [identifier_val]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, all_vals)
    conn.commit()
    conn.close()
    return True

# Delete record
def deleterecord(table: str, **kwargs):
    keys = list(kwargs.keys())
    vals = list(kwargs.values())
    flds = [f"{k}=?" for k in keys]
    sql = f"DELETE FROM {table} WHERE {' AND '.join(flds)}"
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, vals)
    conn.commit()
    conn.close()
    return True
