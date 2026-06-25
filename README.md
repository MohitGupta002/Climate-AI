# 🌍 AI Climate Risk Assistant

> An AI-powered bilingual chatbot (English + हिंदी) that delivers real-time climate risk analysis, heatwave alerts, flood warnings, and air quality reports — grounded in IPCC AR6, NDMA guidelines, and India's NAPCC missions.

**Aligned with UN SDG 13 (Climate Action)**

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat** | RAG-powered answers using IBM Granite 3.3-8B + Google Gemini 2.5 Flash |
| 🌡️ **Real-time Data** | Live weather, AQI (PM2.5), and flood risk from Open-Meteo & OpenAQ |
| 🔴 **Risk Dashboard** | Color-coded heat/air/flood risk assessment (NDMA thresholds) |
| 🇮🇳 **Bilingual** | Full Hindi + English support with auto-detection |
| 🔐 **Auth** | Register/login to save chats; anonymous users get fresh sessions |
| 📚 **Knowledge Base** | IPCC AR6, NDMA Heatwave Guidelines, NAPCC 8 Missions indexed in ChromaDB |
| 📱 **Responsive** | Mobile-first design |

---

## 🏗️ Tech Stack

```
Frontend:  React 18 + Vite + Zustand + Vanilla CSS
Backend:   Python 3.11 + FastAPI (async)
LLM:       IBM Granite 3.3-8B (HuggingFace API) + Google Gemini 2.5 Flash
Embeddings: sentence-transformers/all-MiniLM-L6-v2 (local)
Vector DB: ChromaDB (local)
Auth:      JWT (python-jose) + bcrypt (passlib)
Database:  SQLite (aiosqlite + SQLAlchemy async)
APIs:      Open-Meteo, OpenAQ, Open-Meteo Flood (GloFAS)
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.11+
- Node.js 18+
- API Keys: at least one of: Gemini API key OR HuggingFace token

### 1. Clone & Configure

```bash
# Copy env template
cp .env.example .env
# Edit .env and add your API keys
```

**Get your free API keys:**
- Gemini: https://aistudio.google.com/app/apikey
- HuggingFace: https://huggingface.co/settings/tokens

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Index climate knowledge base (one-time)
python scripts/ingest_documents.py

# Start backend
uvicorn main:app --reload --port 8000
```

Backend runs at: http://localhost:8000
API docs at: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend

npm install
npm run dev
```

Frontend runs at: http://localhost:5173

---

## 🐳 Docker (Recommended for Local)

```bash
# 1. Copy and fill env file
cp .env.example .env
# Edit .env with your API keys

# 2. Start everything
docker-compose up --build

# 3. Index documents (run once)
docker-compose exec backend python scripts/ingest_documents.py
```

Open: http://localhost:5173

---

## 📁 Project Structure

```
Sustainability AI/
├── backend/
│   ├── main.py              ← FastAPI app
│   ├── config.py            ← Settings (reads .env)
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── api/
│   │   ├── auth.py          ← Register / Login / Me
│   │   ├── chat.py          ← POST /chat (main endpoint)
│   │   ├── weather.py       ← GET /weather
│   │   ├── aqi.py           ← GET /aqi
│   │   └── flood.py         ← GET /flood
│   ├── core/
│   │   ├── auth.py          ← JWT + bcrypt utilities
│   │   ├── data_fetcher.py  ← Open-Meteo + OpenAQ async fetchers
│   │   ├── risk_engine.py   ← NDMA-based risk scoring
│   │   ├── vector_store.py  ← ChromaDB wrapper
│   │   ├── llm_client.py    ← Gemini + Granite + Mock
│   │   └── rag_pipeline.py  ← Full bilingual RAG pipeline
│   ├── db/
│   │   ├── database.py      ← Async SQLAlchemy + SQLite
│   │   └── models.py        ← User, ChatSession, ChatLog
│   ├── data/raw/            ← Climate knowledge documents
│   └── scripts/
│       └── ingest_documents.py ← One-time indexing
│
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── index.css        ← Full design system
    │   ├── components/
    │   │   ├── Sidebar.jsx      ← Chat history + auth
    │   │   ├── Header.jsx       ← City picker + language toggle
    │   │   ├── RiskDashboard.jsx← Heat/Air/Flood cards
    │   │   ├── ChatWindow.jsx   ← Main chat interface
    │   │   ├── MessageBubble.jsx← Messages + citations
    │   │   ├── InputBar.jsx     ← Input + quick chips
    │   │   └── AuthModal.jsx    ← Login/Register modal
    │   ├── api/client.js        ← Axios API client
    │   └── store/chatStore.js   ← Zustand state
    └── vite.config.js
```

---

## 🔑 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/chat` | Optional | Send message, get AI response + risk data |
| GET | `/api/chat/history` | Required | Get saved chat sessions |
| GET | `/api/chat/session/{id}` | Required | Get session messages |
| GET | `/api/weather?city=Delhi` | No | Current weather + 7-day forecast |
| GET | `/api/aqi?city=Delhi` | No | Air quality data |
| GET | `/api/flood?city=Delhi` | No | Flood risk + river discharge |
| POST | `/api/auth/register` | No | Create account |
| POST | `/api/auth/login` | No | Get JWT token |
| GET | `/api/auth/me` | Required | Current user profile |

---

## 🧪 Testing

```bash
cd backend
pytest tests/ -v
```

---

## 🌡️ Risk Level Reference

| Level | Heat (°C) | PM2.5 (µg/m³) | Flood (m³/s) |
|---|---|---|---|
| ✅ LOW | < 37 | < 60 | < 500 |
| ⚠️ MODERATE | 37–40 | 60–90 | 500–1500 |
| 🔴 HIGH | 40–45 | 90–150 | 1500–3000 |
| 🆘 CRITICAL | ≥ 45 | > 150 | > 3000 |

---

## 🆘 Emergency Contacts

- **NDMA Helpline**: 1078
- **National Emergency**: 112
- **Ambulance**: 108

---

## 📚 Knowledge Sources

- IPCC Sixth Assessment Report (AR6) — WG1 Chapter 11
- NDMA Heat Wave Guidelines 2016/2024
- India NAPCC 2008 — Eight National Missions
- Open-Meteo — Weather & Flood APIs
- OpenAQ — Air Quality API

---

## 🤝 Contributing

1. Fork the repo
2. Add knowledge documents to `backend/data/raw/`
3. Re-run `python scripts/ingest_documents.py`
4. Submit a PR

---

*Disclaimer: This is AI assistance, not an official government warning. Always verify with IMD, NDMA, and CPCB for authoritative advisories.*
