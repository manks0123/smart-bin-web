from flask import Flask, request, jsonify, render_template
import requests
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# ===============================
# Firebase Firestore Config
# ===============================
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase-key.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()

# ===============================
# LINE Messaging API Config
# ===============================
LINE_TOKEN = "Gnk2i0pTsJVeh/mUBz/FXQrfYIi4vA8vruowA3vMJXXpFl/f54AjSXHmGotHWE5FqKn1lWMIjl9+nbkS8jLhOpw/L7qcWrE5dMMBWwpxGUpE0i2Ar7Yv37SiYuPgJ5qSPpNMFR0GKjN+D+b0ETPFZQdB04t89/1O/w1cDnyilFU="
USER_ID = "Ua6a3bf4f1ec8d20372bc3fc9f1b5743a"

def send_line_message(message):
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_TOKEN}"
    }
    payload = {
        "to": USER_ID,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }
    res = requests.post(url, headers=headers, json=payload)
    print("LINE response:", res.status_code)

# ===============================
# API: Update bin level (ESP32 ยิงมา)
# ===============================
@app.route("/update_bin", methods=["POST"])
def update_bin():
    data = request.get_json(force=True)

    bin_id = data.get("bin_id")
    bin_type = data.get("type")
    level = data.get("level")

    if not bin_id or not bin_type or level is None:
        return jsonify({"error": "Invalid data"}), 400

    doc_ref = db.collection("bins").document(bin_id)
    doc = doc_ref.get()

    if not doc.exists:
        return jsonify({"error": "Bin not found"}), 404

    bin_data = doc.to_dict()
    sub_bin = bin_data["sub_bins"].get(bin_type)

    if sub_bin is None:
        return jsonify({"error": "Sub bin not found"}), 404

    notified = sub_bin.get("notified", False)

    doc_ref.update({
        f"sub_bins.{bin_type}.level": level,
        f"sub_bins.{bin_type}.level_updated_at": firestore.SERVER_TIMESTAMP
    })

    if level >= 80 and not notified:
        send_line_message(
            f"🚨 ถัง {bin_type} เต็ม\nระดับ {level}%"
        )
        doc_ref.update({
            f"sub_bins.{bin_type}.notified": True
        })

    if level < 80 and notified:
        doc_ref.update({
            f"sub_bins.{bin_type}.notified": False
        })

    return jsonify({"status": "ok", "level": level})


# ===============================
# API: Get all bins (dashboard)
# ===============================
@app.route("/bins")
def get_bins():
    result = []
    docs = db.collection("bins").stream()

    for doc in docs:
        item = doc.to_dict()
        item["id"] = doc.id
        result.append(item)

    return jsonify(result)

# ===============================
# Dashboard page
# ===============================
@app.route("/dashboard")
def dashboard():
    return render_template("index.html")

# ===============================
# Home
# ===============================
@app.route("/")
def home():
    return "<h2>Smart Trash Backend (Firestore) 🚀</h2>"

# ===============================
# Run server
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
