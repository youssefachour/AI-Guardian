# /home/youssef-achour/AI-Guardian/scripts/log_watcher.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import time
import re
from datetime import datetime
import joblib
import pandas as pd
from pathlib import Path
import numpy as np
from alert_manager import send_telegram_alert
from scripts.database_manager import insert_alert  # ✅ Intégration SQLite


# --- Chargement du modèle IA ---
model_path = Path(__file__).resolve().parent.parent / "models" / "ai_guardian_iforest.pkl"
encoders_path = Path(__file__).resolve().parent.parent / "models" / "ai_guardian_iforest_encoders.pkl"
model = joblib.load(model_path)
encoders = joblib.load(encoders_path)

if isinstance(encoders, tuple):
    encoders = {"user": encoders[0], "event_type": encoders[1]}

log_file = "/var/log/auth.log"
alerts_file = Path(__file__).resolve().parent.parent / "data" / "alerts.log"

print(f"📡 Surveillance des logs Linux en temps réel : {log_file}")
print(f"🪶 Les alertes seront enregistrées dans : {alerts_file}")

# --- Analyse d'une ligne ---
def parse_log_line(line):
    pattern = r"(?P<timestamp>\d{4}-\d{2}-\d{2}T[^\s]+)\s+\S+\s+(?P<process>\w+)\[?\d*\]?:\s+(?P<user>[a-zA-Z0-9_-]+)"
    match = re.match(pattern, line)
    if not match:
        return None
    return {
        "timestamp": match.group("timestamp"),
        "cpu_percent": 0.0,
        "mem_percent": 0.0,
        "num_procs": 0,
        "user": match.group("user"),
        "src_ip": "localhost",
        "event_type": match.group("process"),
        "success": 1 if "session opened" in line else 0
    }

# --- Encodage robuste ---
def safe_encode(le, value):
    if value not in le.classes_:
        le.classes_ = np.append(le.classes_, "unknown")
        value = "unknown"
    return le.transform([value])[0]

# --- Détection IA ---
def detect_anomaly(event):
    df = pd.DataFrame([event])
    df["user_enc"] = df["user"].apply(lambda x: safe_encode(encoders["user"], x))
    df["event_enc"] = df["event_type"].apply(lambda x: safe_encode(encoders["event_type"], x))
    df["ip_enc"] = 0
    df = df.drop(columns=["timestamp", "user", "src_ip", "event_type"])
    df = df[["cpu_percent","mem_percent","num_procs","user_enc","ip_enc","event_enc","success"]]
    return model.predict(df)[0] == -1

# --- Boucle principale ---
with open(log_file, "r") as f:
    f.seek(0, 2)
    while True:
        line = f.readline()
        if not line:
            time.sleep(1)
            continue

        event = parse_log_line(line)
        if not event:
            continue

        if detect_anomaly(event):
            timestamp = datetime.now().isoformat()
            message = f"⚠️ Anomalie détectée : {event['user']} via {event['event_type']} ({timestamp})"

            print(f"[{timestamp}] {message}")

            # Sauvegarde fichier
            with open(alerts_file, "a") as alert_log:
                alert_log.write(message + "\n")

            # Sauvegarde SQLite
            insert_alert(
                source="System",
                alert_type="auth_log",
                src_ip="localhost",
                dst_ip="-",
                protocol="-",
                message=message.strip()
            )

            # Envoi Telegram
            send_telegram_alert(message)
