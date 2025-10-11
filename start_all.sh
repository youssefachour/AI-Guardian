#!/bin/bash
echo "🚀 Lancement complet du projet AI-Guardian..."
cd /home/youssef-achour/AI-Guardian

# Active l’environnement virtuel Python
source venv/bin/activate

# Création du dossier logs s’il n’existe pas
mkdir -p logs

# Démarrage de Zeek (en arrière-plan)
echo "[1/6] 🛰️ Démarrage de Zeek..."
sudo /opt/zeek/bin/zeek -C -i wlo1 local > logs/zeek_output.log 2>&1 &

# Démarrage du Zeek watcher (analyse réseau IA)
echo "[2/6] 👁️ Démarrage du module Zeek watcher (IA)..."
python3 scripts/zeek_watcher.py > logs/zeek_watcher.log 2>&1 &

# Démarrage du Log watcher (analyse auth.log IA)
echo "[3/6] 🧠 Démarrage du module Log watcher (auth.log)..."
sudo -E python3 scripts/log_watcher.py > logs/log_watcher.log 2>&1 &

# Démarrage du gestionnaire d’alertes Telegram
echo "[4/6] 📲 Démarrage du gestionnaire d’alertes Telegram..."
python3 scripts/alert_manager.py > logs/alert_manager.log 2>&1 &

# Démarrage du dashboard Streamlit
echo "[5/6] 📊 Démarrage du dashboard IA-Guardian..."
cd dashboard
streamlit run app.py --server.port=8502 > ../logs/dashboard.log 2>&1 &

# Confirmation
echo "[6/6] ✅ Tous les modules AI-Guardian sont lancés avec succès."
echo "🌐 Dashboard accessible sur : http://localhost:8502"
echo "📡 Surveillance active : Zeek + Auth.log + Telegram + SQLite"
