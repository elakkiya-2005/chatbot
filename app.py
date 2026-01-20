from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime
import os

app = Flask(__name__)

# ==============================
# API CONFIG
# ==============================
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "deepseek/deepseek-chat"
API_KEY = os.getenv("OPENROUTER_API_KEY")  # set in environment

if not API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY not set")

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are a Smart Travel Assistant. "
        "You help users with trip planning, destinations, itineraries, "
        "budget travel, hotels, transport, and travel tips. "
        "Respond clearly, friendly, and practically."
    )
}

conversation_history = [SYSTEM_PROMPT]

# ==============================
# UTIL
# ==============================
def get_time():
    return datetime.now().strftime("%H:%M")

def trim_history(limit=10):
    global conversation_history
    if len(conversation_history) > limit:
        conversation_history = [SYSTEM_PROMPT] + conversation_history[-(limit - 1):]

# ==============================
# FALLBACK (NO API)
# ==============================
def fallback_response(msg):
    msg = msg.lower()

    if "goa" in msg:
        return (
            "🏖 **Goa Trip Plan (3 Days)**\n\n"
            "Day 1: Baga Beach, Fort Aguada\n"
            "Day 2: Old Goa churches, Dona Paula\n"
            "Day 3: Shopping, sunset cruise\n\n"
            "Best time: Nov–Feb"
        )

    if "budget" in msg:
        return (
            "💰 **Budget Travel Tips**\n\n"
            "- Travel by bus/train\n"
            "- Use hostels or homestays\n"
            "- Eat local food\n"
            "- Book tickets early"
        )

    if "ooty" in msg:
        return (
            "🌄 **Best Time to Visit Ooty**\n\n"
            "• Oct – June (pleasant weather)\n"
            "• Avoid monsoon if sightseeing"
        )

    if "hello" in msg or "hi" in msg:
        return "👋 Hello! I can help you plan trips, budgets, and destinations."

    return (
        "✈️ Please ask about:\n"
        "• Destinations\n"
        "• Trip planning\n"
        "• Budget travel\n"
        "• Best time to visit\n"
    )

# ==============================
# ROUTES
# ==============================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/send_message", methods=["POST"])
def send_message():
    user_msg = request.json.get("message", "").strip()
    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    conversation_history.append({"role": "user", "content": user_msg})
    trim_history()

    try:
        payload = {
            "model": MODEL,
            "messages": conversation_history,
            "max_tokens": 700,
            "temperature": 0.6
        }

        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()
        reply = data["choices"][0]["message"]["content"]

    except Exception as e:
        print("API error:", e)
        reply = fallback_response(user_msg)

    conversation_history.append({"role": "assistant", "content": reply})

    return jsonify({
        "response": reply,
        "timestamp": get_time()
    })

if __name__ == "__main__":
    app.run(debug=True)
