import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path
from datetime import datetime
import sqlite3
import time

# === Configuration de la page ===
st.set_page_config(
    page_title="AI-Guardian Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🧠 AI-Guardian – Tableau de Bord SOC IA")
st.caption("Surveillance en temps réel : Réseau (Zeek) + Système (auth.log) + IA + SQLite")

# === Base de données ===
DB_PATH = Path("/home/youssef-achour/AI-Guardian/data/ai_guardian.db")

# === Fonction de lecture SQLite ===
def load_alerts():
    """Charge toutes les alertes depuis la base SQLite."""
    if not DB_PATH.exists():
        st.warning("⚠️ Base de données introuvable, aucune alerte à afficher.")
        return pd.DataFrame(columns=["timestamp", "source", "type", "src_ip", "dst_ip", "protocol", "message"])

    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM alerts ORDER BY id DESC", conn)
        conn.close()
        if not df.empty:
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        return df
    except Exception as e:
        st.error(f"Erreur de lecture SQLite : {e}")
        return pd.DataFrame()

# === Actualisation automatique ===
st.sidebar.success("🔁 Rafraîchissement automatique toutes les 10 secondes")
st.sidebar.write(f"🕒 Dernière mise à jour : {datetime.now().strftime('%H:%M:%S')}")

# === Chargement initial des données ===
df = load_alerts()

if df.empty:
    st.info("Aucune alerte détectée pour le moment ✅")
    st.stop()

# === Filtres latéraux ===
st.sidebar.header("🎛️ Filtres")
sources = df["source"].dropna().unique().tolist()
types = df["type"].dropna().unique().tolist()
protocols = df["protocol"].dropna().unique().tolist()

selected_sources = st.sidebar.multiselect("🧩 Source :", sources, default=sources)
selected_types = st.sidebar.multiselect("📁 Type :", types, default=types)
selected_protocols = st.sidebar.multiselect("🌐 Protocole :", protocols, default=protocols)

filtered_df = df[
    (df["source"].isin(selected_sources)) &
    (df["type"].isin(selected_types)) &
    (df["protocol"].isin(selected_protocols))
]

# === Tableau principal ===
st.subheader("📋 Alertes en temps réel")
st.dataframe(
    filtered_df.sort_values("timestamp", ascending=False).head(100),
    use_container_width=True,
    hide_index=True
)

# === Statistiques par type ===
st.subheader("📊 Répartition des alertes par type")
type_stats = filtered_df["type"].value_counts().reset_index()
type_stats.columns = ["Type", "Nombre d’alertes"]

chart_type = alt.Chart(type_stats).mark_bar().encode(
    x=alt.X("Type", sort="-y"),
    y="Nombre d’alertes",
    color="Type"
).properties(height=300)
st.altair_chart(chart_type, use_container_width=True)

# === Répartition par source ===
st.subheader("🛰️ Répartition des alertes par source")
src_stats = filtered_df["source"].value_counts().reset_index()
src_stats.columns = ["Source", "Nombre d’alertes"]

chart_src = alt.Chart(src_stats).mark_bar().encode(
    x=alt.X("Source", sort="-y"),
    y="Nombre d’alertes",
    color="Source"
).properties(height=300)
st.altair_chart(chart_src, use_container_width=True)

# === Chronologie des alertes ===
st.subheader("⏰ Chronologie des alertes")
timeline = (
    filtered_df.groupby(pd.Grouper(key="timestamp", freq="1min"))
    .size()
    .reset_index(name="Nombre")
)
chart_time = alt.Chart(timeline).mark_line(point=True).encode(
    x=alt.X("timestamp:T", title="Heure"),
    y=alt.Y("Nombre", title="Nombre d’alertes"),
    tooltip=["timestamp", "Nombre"]
).properties(height=300)
st.altair_chart(chart_time, use_container_width=True)

# === Pied de page ===
st.caption(f"📅 Dernière actualisation : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
time.sleep(10)
st.rerun()
