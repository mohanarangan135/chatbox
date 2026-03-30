import re
from database import get_db

FAQS = {
    "delivery time": "Standard delivery takes 3-5 business days. Express delivery (1-2 days) is available at checkout.",
    "refund policy": "We offer a 7-day return policy. Items must be unused and in original packaging. Refunds are processed within 5-7 business days.",
    "payment options": "We accept UPI, Credit/Debit cards, Net Banking, and Cash on Delivery (COD).",
    "cancel order": "You can cancel your order within 24 hours of placing it. Go to Order Tracking and click 'Cancel Order'.",
    "track order": "You can track your order using your Order ID on the Order Tracking page.",
    "contact support": "You can reach us at support@shopai.com or call 1800-123-4567 (Mon-Sat, 9AM-6PM).",
    "warranty": "Electronics come with a 1-year manufacturer warranty. Other products have a 6-month warranty.",
    "exchange": "Exchanges are allowed within 7 days for size/color issues. Contact support to initiate.",
}

def check_order_status(text):
    """Extract order ID and return status."""
    match = re.search(r'\b(ORD\d{4}|\d{4,})\b', text.upper())
    if match:
        order_id = match.group(1)
        if not order_id.startswith("ORD"):
            order_id = "ORD" + order_id
        conn = get_db()
        order = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
        conn.close()
        if order:
            return (f"📦 Order <b>{order['order_id']}</b> for <b>{order['product_name']}</b>:<br>"
                    f"Status: <b>{order['status']}</b><br>"
                    f"Delivery: {order['estimated_delivery']}")
        return f"❌ No order found with ID <b>{order_id}</b>. Please check and try again."
    return None

def get_product_recommendations(text):
    """Return products matching budget or category."""
    conn = get_db()
    
    # Budget-based
    budget_match = re.search(r'under\s*[₹rs]?\s*(\d+)', text.lower())
    if budget_match:
        budget = int(budget_match.group(1))
        products = conn.execute(
            "SELECT * FROM products WHERE price <= ? ORDER BY price DESC LIMIT 5", (budget,)
        ).fetchall()
        conn.close()
        if products:
            result = f"🛍️ Products under ₹{budget}:<br>"
            for p in products:
                result += f"• <b>{p['name']}</b> - ₹{p['price']} ({p['category']})<br>"
            return result
        return f"😔 No products found under ₹{budget}."

    # Category-based
    categories = ["electronics", "clothing", "fitness", "kitchen", "home", "footwear", "stationery", "accessories", "beauty", "bags"]
    for cat in categories:
        if cat in text.lower():
            products = conn.execute(
                "SELECT * FROM products WHERE LOWER(category)=? LIMIT 4", (cat,)
            ).fetchall()
            conn.close()
            if products:
                result = f"🛍️ {cat.title()} products:<br>"
                for p in products:
                    result += f"• <b>{p['name']}</b> - ₹{p['price']}<br>"
                return result

    conn.close()
    return None

def rule_based_response(text):
    """Check rule-based patterns before calling AI."""
    lower = text.lower()

    # Order tracking intent
    order_keywords = ["order", "delivery", "shipped", "tracking", "where is my", "status"]
    if any(k in lower for k in order_keywords):
        result = check_order_status(text)
        if result:
            return result
        if any(k in lower for k in ["where is my order", "track my order", "order status"]):
            return "Please share your Order ID (e.g., ORD1001) and I'll fetch the status right away! 📦"

    # Product/recommendation intent
    if any(k in lower for k in ["suggest", "recommend", "under ₹", "under rs", "budget", "cheap", "affordable", "show me", "products"]):
        result = get_product_recommendations(text)
        if result:
            return result

    # Return/refund intent
    if any(k in lower for k in ["return", "refund", "money back"]):
        return ("🔄 <b>Return & Refund Policy:</b><br>"
                "• 7-day return window from delivery date<br>"
                "• Items must be unused & in original packaging<br>"
                "• Refunds processed in 5-7 business days<br>"
                "• To initiate: share your Order ID and reason for return.")

    # FAQ matching
    for keyword, answer in FAQS.items():
        if keyword in lower:
            return f"ℹ️ {answer}"

    # Greetings
    if any(k in lower for k in ["hi", "hello", "hey", "good morning", "good evening"]):
        return ("👋 Hello! I'm ShopAI Support. I can help you with:<br>"
                "• 📦 Order tracking<br>"
                "• 🛍️ Product recommendations<br>"
                "• 🔄 Returns & refunds<br>"
                "• ❓ FAQs<br><br>"
                "What can I help you with today?")

    return None  # Fall through to AI
