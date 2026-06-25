# database.py
import mysql.connector
from config import Config

def get_db():
    """Returns a new MySQL connection."""
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        port=Config.MYSQL_PORT
    )

def query_db(sql, args=(), one=False, commit=False):
    """
    Helper to run any SQL.
    - one=True  → returns single row dict
    - commit=True → for INSERT/UPDATE/DELETE, returns lastrowid
    """
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(sql, args)
    if commit:
        conn.commit()
        last_id = cur.lastrowid
        cur.close(); conn.close()
        return last_id
    rv = cur.fetchone() if one else cur.fetchall()
    cur.close(); conn.close()
    return rv