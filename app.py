import os
import time
import threading
import requests
import yfinance as yf
from flask import Flask

# 1. APNA TELEGRAM DETAILS YAHAN DAALEIN
TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# 2. APNE ALERTS YAHAN ADD KAREIN (Jitne chahein utne)
# Forex ke liye "=X" lagayein (jaise "EURUSD=X", "USDINR=X")
# Crypto ke liye "-USD" (jaise "BTC-USD")
# Indian Stocks ke liye ".NS" (jaise "RELIANCE.NS", "TCS.NS")
ALERTS = [
    {"symbol": "BTC-USD", "target": 95000, "condition": "above", "triggered": False},
    {"symbol": "EURUSD=X", "target": 1.05, "condition": "below", "triggered": False},
    {"symbol": "RELIANCE.NS", "target": 1300, "condition": "above", "triggered": False},
    # Yahan aur alerts copy-paste karke add kar sakte hain
]

app = Flask(__name__)

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Telegram Error: {e}")

def check_prices():
    while True:
        for alert in ALERTS:
            if alert["triggered"]:
                continue
            try:
                ticker = yf.Ticker(alert["symbol"])
                price = ticker.fast_info["last_price"]
                
                hit = (
                    (alert["condition"] == "above" and price >= alert["target"]) or
                    (alert["condition"] == "below" and price <= alert["target"])
                )
                
                if hit:
                    msg = f"🚨 ALERT: {alert['symbol']} is now {price:.2f} (Target: {alert['condition']} {alert['target']})"
                    send_telegram(msg)
                    alert["triggered"] = True
                    print(msg)
            except Exception as e:
                print(f"Error checking {alert['symbol']}: {e}")
        
        time.sleep(60)  # Har 60 second mein check karega

@app.route("/")
def home():
    return "Price Alert Bot is running!"

if __name__ == "__main__":
    # Background mein price check start karein
    threading.Thread(target=check_prices, daemon=True).start()
    
    # Render ke liye port bind karein
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
