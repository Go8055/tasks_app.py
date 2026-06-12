from flask import Flask, request
import requests
import os

app = Flask(__name__)

BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')

def send_telegram(message):
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    )

@app.route('/tasks', methods=['POST'])
def tasks_webhook():
    data = request.json
    if not data:
        return "No data", 400

    tasks = data.get('tasks', [data])

    for task in tasks:
        method = task.get('method', 'N/A').upper()
        status = task.get('status', 'N/A')

        if method == 'REFILL':
            method_emoji = "🔄"
        elif method == 'CANCEL':
            method_emoji = "❌"
        else:
            method_emoji = "⚙️"

        status_lower = str(status).lower()
        if 'complet' in status_lower:
            status_emoji = "✅"
        elif 'progress' in status_lower:
            status_emoji = "⏳"
        elif 'pending' in status_lower:
            status_emoji = "🕐"
        elif 'cancel' in status_lower:
            status_emoji = "🚫"
        else:
            status_emoji = "📊"

        refill_id = task.get('refill_order_id', '') or 'N/A'

        message = (
            f"{method_emoji} *Task Notification — {method}*\n"
            f"🆔 Task ID: `{task.get('task_id', 'N/A')}`\n"
            f"📋 Order ID: `{task.get('order_id', 'N/A')}`\n"
            f"👤 User: `{task.get('username', 'N/A')}` (ID: `{task.get('user_id', 'N/A')}`)\n"
            f"📦 Service: `{task.get('service', 'N/A')}`\n"
            f"🔢 Quantity: `{task.get('quantity', 'N/A')}`\n"
            f"🚀 Start Count: `{task.get('start', 'N/A')}`\n"
            f"🔗 Link: `{task.get('link', 'N/A')}`\n"
            f"🏷️ Type: `{task.get('type', 'N/A')}`\n"
            f"🔁 Refill Order ID: `{refill_id}`\n"
            f"📅 Date: `{task.get('date', 'N/A')}`\n"
            f"{status_emoji} Status: `{status}`"
        )
        send_telegram(message)

    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
