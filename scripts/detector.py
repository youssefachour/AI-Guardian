#!/usr/bin/env python3
# detector.py
import pandas as pd
import joblib
import os
import time
from datetime import datetime

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/features.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/ai_guardian_iforest.pkl")
ENCODER_PATH = MODEL_PATH.replace(".pkl", "_encoders.pkl")
ALERTS_PATH = os.path.join(os.path.dirname(__file__), "../data/alerts.log")

def detect_anomalies():
    model = joblib.load(MODEL_PATH)
    le_user, le_ip, le_event = joblib.load(ENCODER_PATH)

    df = pd.read_csv(DATA_PATH)
    X = df.copy()

    # Encoder les colonnes textuelles comme à l’entraînement
    X["user_enc"] = le_user.transform(X["user"].fillna("unknown"))
    X["ip_enc"] = le_ip.transform(X["src_ip"].fillna("unknown"))
    X["event_enc"] = le_event.transform(X["event_type"].fillna("other"))

    features = ["cpu_percent", "mem_percent", "num_procs", "user_enc", "ip_enc", "event_enc", "success"]
    preds = model.predict(X[features])

    df["anomaly"] = preds  # -1 = anomalie, 1 = normal
    anomalies = df[df["anomaly"] == -1]

    if not anomalies.empty:
        with open(ALERTS_PATH, "a") as f:
            for _, row in anomalies.iterrows():
                alert = f"[{datetime.now().isoformat()}] ⚠️  Anomalie détectée : user={row['user']}, ip={row['src_ip']}, event={row['event_type']}, cpu={row['cpu_percent']}%, mem={row['mem_percent']}%\n"
                print(alert.strip())
                f.write(alert)
    else:
        print(f"[{datetime.now().isoformat()}] ✅  Aucun comportement suspect détecté.")

if __name__ == "__main__":
    print("🚀 AI-Guardian – surveillance en temps réel...")
    try:
        while True:
            detect_anomalies()
            time.sleep(5)  # vérifie toutes les 5 s
    except KeyboardInterrupt:
        print("🛑  Surveillance arrêtée.")

