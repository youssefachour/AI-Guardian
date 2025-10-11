# /home/youssef-achour/AI-Guardian/scripts/zeek_watcher.py
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import time
import pandas as pd
from pathlib import Path
from datetime import datetime
import joblib
import numpy as np
import os
from alert_manager import send_telegram_alert
from scripts.database_manager import insert_alert  # ✅ Intégration SQLite


# --- Chargement modèle IA ---
base_dir = Path(__file__).resolve().parent.parent
model_path = base_dir / "models" / "ai_guardian_iforest.pkl"
encoders_path = base_dir / "models" / "ai_guardian_iforest_encoders.pkl"
model = joblib.load(model_path)
encoders = joblib.load(encoders_path)

if isinstance(encoders, tuple):
    encoders = {"user": encoders[0], "event_type": encoders[1]}

zeek_log = base_dir / "conn.log"
print(f"📡 Surveillance Zeek en temps réel : {zeek_log}")

# --- Encodage sécurisé ---
def safe_encode(le, value):
    if value not in le.classes_:
        le.classes_ = np.append(le.classes_, "unknown")
        value = "unknown"
    return le.transform([value])[0]

# --- Détection IA ---
def detect_anomaly(event):
    df = pd.DataFrame([event])
    df["user_enc"] = 0
    df["event_enc"] = 0
    df["ip_enc"] = 0
    df = df.drop(columns=["timestamp"])
    expected = ["cpu_percent","mem_percent","num_procs","user_enc","ip_enc","event_enc","success"]
    for col in expected:
        if col not in df.columns:
            df[col] = 0
    df = df[expected]
    return model.predict(df)[0] == -1

# --- Lecture continue ---
with open(zeek_log, "r") as f:
    f.seek(0, os.SEEK_END)
    while True:
        line = f.readline()
        if not line:
            time.sleep(1)
            continue

        if line.startswith("#"):
            continue

        parts = line.strip().split("\t")
        if len(parts) < 10:
            continue

        event = {
            "timestamp": datetime.now().isoformat(),
            "cpu_percent": 0.0,
            "mem_percent": 0.0,
            "num_procs": 0,
            "user": "system",
            "src_ip": parts[2],
            "event_type": parts[6],
            "success": 1 if parts[6] in ("dns", "http") else 0
        }

        if detect_anomaly(event):
            msg = f"🚨 Anomalie réseau détectée : {parts[2]} → {parts[4]} ({parts[6]})"
            print(f"[{datetime.now().isoformat()}] {msg}")

            # ✅ Enregistrement SQLite
            insert_alert(
                source="Network",
                alert_type="zeek_conn",
                src_ip=parts[2],
                dst_ip=parts[4],
                protocol=parts[6],
                message=msg
            )

            # ✅ Envoi Telegram
            send_telegram_alert(msg)
