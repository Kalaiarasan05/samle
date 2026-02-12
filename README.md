# 🤖 Customer Service Chatbot - NLP Learning Project

A beginner-friendly Python project demonstrating two approaches to building a customer service chatbot: **Rule-Based Pattern Matching** and **NLP-Based Intent Classification**.

Built as part of an AI/ML internship to learn NLP fundamentals through hands-on implementation.

---

## 🎯 Project Overview

This repository contains **two complete implementations** of a customer service chatbot for an e-commerce platform (ShopEase):

1. **Version A (Rule-Based)**: Uses pattern matching with regex - simple, predictable, great for learning fundamentals
2. **Version B (NLP-Based)**: Uses TF-IDF vectorization + Naive Bayes classification - smarter intent recognition, machine learning foundation

Both versions handle common customer service queries:
- Order tracking and status
- Returns and refunds
- Payment methods
- Shipping information
- Contact details and working hours
- Account assistance

---

## 📁 Project Structure

customer-service-chatbot/
│
├── README.md # This file
├── requirements.txt # Python dependencies
├── .gitignore # Git ignore rules
│
├── version_a_rule_based/ # Pattern-matching approach
│ ├── chatbot.py # Main chatbot script
│ ├── intents.json # Intent definitions
│ └── README.md # Version A documentation
│
├── version_b_nlp_based/ # Machine learning approach
│ ├── chatbot_nlp.py # Main NLP chatbot
│ ├── train_model.py # Model training script
│ ├── intents.json # Training data
│ └── README.md # Version B documentation
│
└── docs/ # Additional documentation
├── architecture.md # System architecture
└── extension_ideas.md # Future enhancements

text

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/customer-service-chatbot.git
cd customer-service-chatbot
## Web UI (Flask)

Version B now includes a browser-based chatbot UI with a Flask backend.

### Run the web chatbot

```bash
cd customer-service-chatbot/version_b_nlp_based
python web_app.py
```

Open `http://127.0.0.1:5000` in your browser.

### API endpoints

- `GET /` : Chat UI page
- `GET /api/health` : Returns service health and model availability
- `POST /api/chat` : Accepts `{"message": "..."}` and returns chatbot reply
- `POST /api/reset` : Clears current browser session chat history

### Notes

- The web app reuses `chatbot_model.pkl` and `intent_map.pkl` in `version_b_nlp_based`.
- If model files are missing, `/api/health` and `/api/chat` return clear error details.
- Existing CLI chatbot flow in `chatbot_nlp.py` remains available.
