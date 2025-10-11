#!/usr/bin/env python3
# train_model.py
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
import joblib
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/features.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/ai_guardian_iforest.pkl")

def main():
    print(f"📂 Chargement du dataset : {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)

    # Supprimer la colonne timestamp (non utile pour l’entraînement)
    X = df.drop(columns=["timestamp"])

    # Encoder les colonnes catégorielles (user, src_ip, event_type)
    le_user = LabelEncoder()
    le_ip = LabelEncoder()
    le_event = LabelEncoder()

    X["user_enc"] = le_user.fit_transform(X["user"])
    X["ip_enc"] = le_ip.fit_transform(X["src_ip"])
    X["event_enc"] = le_event.fit_transform(X["event_type"])

    # Garder uniquement les colonnes numériques
    features = ["cpu_percent", "mem_percent", "num_procs", "user_enc", "ip_enc", "event_enc", "success"]
    X = X[features]

    print("🔧 Entraînement du modèle IsolationForest...")
    model = IsolationForest(
        n_estimators=200,
        contamination=0.1,  # proportion d'anomalies estimée
        random_state=42
    )
    model.fit(X)

    # Sauvegarder le modèle et les encodeurs
    os.makedirs(os.path.join(os.path.dirname(__file__), "../models"), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump((le_user, le_ip, le_event), MODEL_PATH.replace(".pkl", "_encoders.pkl"))

    print(f"✅ Modèle sauvegardé dans : {MODEL_PATH}")
    print("✨ Entraînement terminé avec succès !")

if __name__ == "__main__":
    main()
