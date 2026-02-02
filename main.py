import os
import numpy as np
import requests
from flask import Flask, request

BOT_TOKEN = os.environ.get("8545834126:AAGFK7BheGx-jSrCDErvs0ClpCU5NUP-G5U")
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)

# -------------------- TELEGRAM --------------------

def send_message(chat_id, text):
    requests.post(
        f"{API_URL}/sendMessage",
        json={"chat_id": chat_id, "text": text}
    )

@app.route("/", methods=["GET"])
def home():
    return "Bot ayakta"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()

    if "message" not in data:
        return "ok"

    message = data["message"]
    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if text == "/start":
        send_message(
            chat_id,
            "🤖 Maç analiz botu hazır.\n"
            "Kullanım:\n"
            "/analiz takim1 takim2"
        )

    elif text.startswith("/analiz"):
        try:
            _, ev, dep = text.split()
            result = analyze_match(ev, dep)
            send_message(chat_id, result)
        except:
            send_message(chat_id, "❌ Kullanım: /analiz takim1 takim2")

    return "ok"

# -------------------- ALGORİTMA --------------------

def analyze_match(ev, dep):
    # MOCK SEZON PROFİLİ (yerine gerçek veriler gelecek)
    ev_profile = {
        "first_half": {"points": 1, "goals": 0.5},
        "second_half": {"points": -1, "goals": -0.5}
    }

    dep_profile = {
        "first_half": {"points": 1, "goals": 0.5},
        "second_half": {"points": 3, "goals": 2}
    }

    scores = {}
    total_score = 0

    # 0–5 TÜM SKORLAR
    for ev_gol in range(0, 6):
        for dep_gol in range(0, 6):
            score = score_fit(ev_gol, dep_gol, ev_profile, dep_profile)
            scores[f"{ev_gol}-{dep_gol}"] = score
            total_score += score

    # Normalize → yüzde
    probabilities = {
        k: round((v / total_score) * 100, 2)
        for k, v in scores.items()
    }

    best = max(probabilities, key=probabilities.get)

    text = f"📊 {ev.upper()} – {dep.upper()}\n"
    text += f"🎯 En uyumlu skor: {best} (%{probabilities[best]})\n\n"
    text += "📌 Diğer güçlü senaryolar:\n"

    for k, v in sorted(probabilities.items(), key=lambda x: x[1], reverse=True)[1:6]:
        text += f"{k} → %{v}\n"

    return text

def score_fit(ev_gol, dep_gol, ev_p, dep_p):
    # Gol farkı uyumu (eşitsizlik sadeleştirme)
    goal_balance = abs((dep_gol - ev_gol) - 1)

    # İkinci yarı etkisi (senin algoritmanın kalbi)
    second_half_effect = (
        dep_p["second_half"]["goals"] -
        ev_p["second_half"]["goals"]
    )

    score = (
        max(0, 5 - goal_balance) +
        (dep_gol * 1.5) +
        second_half_effect * 2
    )

    return max(score, 0.1)

# --------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
