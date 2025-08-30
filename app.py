from flask import Flask, render_template, request, jsonify
import scraper
import json
import threading
import time
from telegram import Bot

app = Flask(__name__)

# === Настройки Telegram ===
TELEGRAM_TOKEN = "7409861002:AAGGi4eMAEfnGHe0Fca99rcqRkkPQBHNwo0"
CHAT_ID = 347995635

bot = Bot(token=TELEGRAM_TOKEN)

def send_telegram_message(text):
    try:
        bot.send_message(chat_id=CHAT_ID, text=text, parse_mode='HTML')
    except Exception as e:
        print(f"Ошибка отправки в Telegram: {e}")

# === Загрузка предметов ===
def load_items():
    try:
        with open('items.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return [
            "AK-47 | Redline",
            "M4A4 | Hellfire",
            "Desert Eagle | Hypnotic",
            "AWP | Dragon Lore",
            "Glock-18 | Fade"
        ]

# === Фоновая проверка каждые 10 минут ===
def background_checker():
    while True:
        time.sleep(600)  # 10 минут
        items = load_items()
        for item_name in items:
            result = scraper.analyze_item(item_name)
            if result and result['profit'] > 50:  # Прибыль > 50₽
                msg = f"""
🔥 <b>Выгодная сделка найдена!</b>

📦 Предмет: {result['name']}
🛒 Покупка в Steam: {result['cost_with_fee']} ₽
💰 Продажа на Market: {result['market_price']} ₽
✅ Чистая прибыль: {result['profit']} ₽
📈 ROI: {result['roi']}%
                """
                send_telegram_message(msg)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    item_name = data.get('name', '').strip()
    if not item_name:
        return jsonify({"error": "Имя предмета не указано"}), 400

    result = scraper.analyze_item(item_name)
    if result:
        return jsonify(result)
    else:
        return jsonify({"error": "Не удалось получить данные"}), 500

@app.route('/bulk-analyze')
def bulk_analyze():
    items = load_items()
    results = []
    for item in items:
        result = scraper.analyze_item(item)
        if result and result['profit'] > 10:
            results.append(result)
    results.sort(key=lambda x: x['profit'], reverse=True)
    return jsonify(results)

if __name__ == '__main__':
    thread = threading.Thread(target=background_checker, daemon=True)
    thread.start()
    app.run(host='0.0.0.0', port=5000)