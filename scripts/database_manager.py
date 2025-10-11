import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("/home/youssef-achour/AI-Guardian/data/ai_guardian.db")

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            source TEXT,
            type TEXT,
            src_ip TEXT,
            dst_ip TEXT,
            protocol TEXT,
            message TEXT
        )
    """)
    conn.commit()
    conn.close()

def insert_alert(source, alert_type, src_ip, dst_ip, protocol, message):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO alerts (timestamp, source, type, src_ip, dst_ip, protocol, message)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (datetime.now().isoformat(), source, alert_type, src_ip, dst_ip, protocol, message))
    conn.commit()
    conn.close()

def get_all_alerts():
    conn = sqlite3.connect(DB_PATH)
    df = None
    try:
        import pandas as pd
        df = pd.read_sql_query("SELECT * FROM alerts ORDER BY id DESC", conn)
    except Exception as e:
        print(f"Erreur lecture DB : {e}")
    conn.close()
    return df

# Création à l’import
init_db()
