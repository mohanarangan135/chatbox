from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
from database import init_db, get_db
from chatbot import rule_based_response

load_dotenv()
app = Flask(__name__, static_folder="static")
CORS(app)

# Initialize DB on startup
init_db()

# Try to load OpenAI
try:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    AI_AVAILABLE = bool(os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_API_KEY") != "your_openai_api_key_here")
except Exception:
    AI_AVAILABLE = False

SYSTEM_PROMPT = """You are ShopAI, a friendly and helpful customer support agent for an online shopping store.
You help customers with orders, products, returns, refunds, and general shopping queries.
Keep responses concise, warm, and helpful. Use emojis occasionally. 
If asked about specific order IDs or product prices, say you need to check the system."""

conversation_store = {}  # session_id -> message history

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Try rule-based first
    rule_response = rule_based_response(user_message)
    if rule_response:
        return jsonify({"reply": rule_response, "source": "rule"})

    # Fall back to AI
    if AI_AVAILABLE:
        if session_id not in conversation_store:
            conversation_store[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        conversation_store[session_id].append({"role": "user", "content": user_message})
        
        # Keep last 10 messages to avoid token overflow
        messages = conversation_store[session_id][-10:]
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=300,
            temperature=0.7
        )
        reply = response.choices[0].message.content
        conversation_store[session_id].append({"role": "assistant", "content": reply})
        return jsonify({"reply": reply, "source": "ai"})

    # Fallback response
    return jsonify({
        "reply": ("🤔 I'm not sure about that, but I can help you with:<br>"
                  "• Order tracking (share your Order ID)<br>"
                  "• Product recommendations<br>"
                  "• Returns & refunds<br>"
                  "• Delivery & payment FAQs<br><br>"
                  "What would you like to know?"),
        "source": "fallback"
    })

@app.route("/api/products")
def get_products():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return jsonify([dict(p) for p in products])

@app.route("/api/orders/<order_id>")
def get_order(order_id):
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id.upper(),)).fetchone()
    conn.close()
    if order:
        return jsonify(dict(order))
    return jsonify({"error": "Order not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
