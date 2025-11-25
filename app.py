from flask import Flask, request
import csv
from datetime import datetime
import os

app = Flask(__name__)

CSV_FILE = "signals.csv"

# Tworzymy plik z nagłówkami jeśli nie istnieje
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            "received_utc", "symbol", "interval", "bar_time",
            "open", "high", "low", "close", "signal", "comment"
        ])

@app.route('/', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        return "<h3>TradingView blackbox collector działa!</h3>Webhook gotowy."

    data = request.get_json(force=True) or {}
    message = data.get('message', str(data))

    parsed = {"received_utc": datetime.utcnow().isoformat()}
    for line in message.split('\n'):
        if ':' in line:
            k, v = line.split(':', 1)
            key = k.strip().lower().replace(' ', '_').replace('-', '_')
            parsed[key] = v.strip()

    row = [
        parsed.get('received_utc'),
        parsed.get('symbol', ''),
        parsed.get('interval', ''),
        parsed.get('bar_time', ''),
        parsed.get('open_price') or parsed.get('open', ''),
        parsed.get('high', ''),
        parsed.get('low', ''),
        parsed.get('close_price') or parsed.get('close', ''),
        parsed.get('signal', '').upper(),
        parsed.get('comment', '')
    ]

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)

    print(f"{row[3]} → {row[8]} @ {row[7]}")
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
