# /home/youssef-achour/AI-Guardian/scripts/alert_manager.py
import requests

# --- Configuration Telegram ---
TELEGRAM_TOKEN = "8237961030:AAHl2RbqzT80nl7vW88XbAIdPUz9prVH83g"
CHAT_ID = "5259974791"

def send_telegram_alert(message: str):
    """Envoie une alerte Telegram via le bot AI-Guardian."""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}

    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            print(f"📩 Alerte envoyée sur Telegram : {message}")
        else:
            print(f"⚠️ Erreur Telegram : {response.text}")
    except Exception as e:
        print(f"❌ Échec de l'envoi Telegram : {e}")

if __name__ == "__main__":
    send_telegram_alert("🚨 Test réussi : ton bot AI-Guardian fonctionne !")
