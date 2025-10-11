# AI-Guardian
# 🧠 AI-Guardian

**AI-Guardian** est un système intelligent de détection d’anomalies réseau et système, combinant **Zeek**, **Machine Learning (Isolation Forest)** et **Streamlit** pour offrir une surveillance en temps réel et une visualisation claire des menaces.

## 🚀 Objectif du projet
L’objectif principal d’AI-Guardian est de renforcer la sécurité des systèmes et réseaux grâce à une approche hybride :
- Surveillance en continu des logs systèmes Linux (`/var/log/auth.log`)  
- Analyse des connexions réseau via **Zeek IDS**  
- Détection automatique des comportements anormaux par un modèle d’**IA**  
- Envoi instantané d’alertes via **Telegram Bot**  
- Visualisation en temps réel sur un **dashboard web Streamlit**

## ⚙️ Composants principaux
- **Zeek Watcher** → Surveille et analyse les flux réseau  
- **Log Watcher** → Surveille les journaux système (authentifications, sudo, etc.)  
- **AI Model (Isolation Forest)** → Détecte les anomalies de comportement  
- **Alert Manager** → Gère l’envoi d’alertes Telegram  
- **Dashboard Streamlit** → Interface visuelle interactive  
- **SQLite Database** → Stockage des alertes détectées

## 🧩 Architecture générale
┌────────────┐ ┌────────────┐ ┌────────────┐
│ Zeek IDS │──────▶ │ AI Core │──────▶ │ Telegram │
└────────────┘ └────────────┘ └────────────┘
│ │
▼ ▼
/var/log/auth.log Dashboard Web


## 📊 Fonctionnalités clés
- Détection IA des anomalies réseau et système  
- Visualisation en temps réel via Streamlit  
- Alerte instantanée sur Telegram  
- Intégration complète avec SQLite  
- Lancement automatique via script `start_all.sh`

## 💻 Technologies utilisées
| Composant | Technologie |
|------------|-------------|
| Intrusion Detection | **Zeek** |
| IA / ML | **Python + Scikit-Learn (Isolation Forest)** |
| Base de données | **SQLite3** |
| Interface | **Streamlit** |
| Automatisation | **Bash** |
| Notifications | **Telegram Bot API** |

## 🧑‍💻 Auteur
👤 **Youssef Achour**  
Ingénieur en informatique spécialisé en **Cybersécurité & Intelligence Artificielle**  
📧 [achour.youssef@outlook.fr](mailto:achour.youssef@outlook.fr)  
🌍 [LinkedIn](https://www.linkedin.com/in/youssef-achour)

---

✨ *AI-Guardian – Une passerelle entre la cybersécurité et l’intelligence artificielle.*
