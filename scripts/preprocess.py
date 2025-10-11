#!/usr/bin/env python3
# preprocess.py
import pandas as pd
import re
import os

INPUT = os.path.join(os.path.dirname(__file__), "../data/events.csv")
OUTPUT = os.path.join(os.path.dirname(__file__), "../data/features.csv")

def extract_features(raw_line):
    """Extrait user, ip, type d’événement, succès/échec depuis le texte brut"""
    user = re.findall(r'for\s+([a-zA-Z0-9_-]+)', raw_line)
    ip = re.findall(r'from\s+([\d\.]+)', raw_line)
    event_type = None
    success = 0

    if "Accepted password" in raw_line:
        event_type = "login"
        success = 1
    elif "Failed password" in raw_line:
        event_type = "login"
        success = 0
    elif "sudo" in raw_line:
        event_type = "sudo"
    elif "authentication failure" in raw_line:
        event_type = "auth_failure"
    else:
        event_type = "other"

    return {
        "user": user[0] if user else "unknown",
        "src_ip": ip[0] if ip else "unknown",
        "event_type": event_type,
        "success": success
    }

def main():
    df = pd.read_csv(INPUT)
    print(f"Chargé {len(df)} événements depuis {INPUT}")

    features = df["raw"].apply(extract_features).apply(pd.Series)
    merged = pd.concat([df.drop(columns=["raw"]), features], axis=1)

    merged.to_csv(OUTPUT, index=False)
    print(f"✅ Fichier sauvegardé : {OUTPUT}")
    print(merged.head())

if __name__ == "__main__":
    main()
