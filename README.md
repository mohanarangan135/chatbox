# ShopAI - AI Customer Support Chatbot

A fully functional AI-powered customer support chatbot integrated into a shopping web app.

## Features
- 🤖 Floating chatbox on every page
- 📦 Real-time order tracking via chat or tracking page
- 🛍️ Product recommendations by budget/category
- 🔄 Return/refund policy handling
- 🧠 Hybrid AI: rule-based + OpenAI GPT fallback
- 💬 Typing animation, quick replies, chat history

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure AI (optional)
Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```
> Without a key, the chatbot uses rule-based responses only — fully functional.

### 3. Run
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

## Sample Order IDs to Test
| Order ID | Status |
|----------|--------|
| ORD1001 | Out for Delivery |
| ORD1002 | Shipped |
| ORD1003 | Processing |
| ORD1004 | Delivered |
| ORD1005 | Cancelled |

## Sample Chat Queries
- "Where is my order ORD1001?"
- "Suggest products under ₹500"
- "What is your refund policy?"
- "Show me electronics"
- "How long does delivery take?"

## Project Structure
```
chatbox project/
├── app.py           # Flask backend + API routes
├── chatbot.py       # Rule-based logic + FAQ engine
├── database.py      # SQLite setup + sample data
├── requirements.txt
├── .env             # API key config
└── static/
    ├── index.html   # Home page
    ├── products.html
    ├── orders.html
    ├── style.css
    └── chat.js      # Chatbox frontend logic
```
