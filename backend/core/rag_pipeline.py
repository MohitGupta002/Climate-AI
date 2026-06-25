"""
RAG Pipeline: combines vector retrieval + LLM generation.
Handles bilingual (Hindi / English) system prompts and citation injection.
"""

import json
from core import vector_store
from core.llm_client import llm_client, detect_language, get_language_instruction
from config import get_settings

settings = get_settings()


# ─── System Prompt (English base) ────────────────────────────────────────────

SYSTEM_PROMPT_EN = """You are an expert AI Climate Risk Assistant specializing in Indian climate conditions and global climate science.

Your expertise covers:
🌡️ Heatwaves — NDMA thresholds, heat action plans, health impacts
🌊 Floods — River discharge, early warning systems, evacuation planning
💨 Air Quality — PM2.5/PM10, CPCB standards, health effects
🌿 Prevention — Trees, green infrastructure, sustainable practices
📋 Government Schemes — NDMA, NAPCC 8 missions, state climate plans
🌍 Climate Science — IPCC AR6 findings, greenhouse effect, SDG 13

Rules:
- Always cite your information source (IPCC, NDMA, WHO, etc.)
- If you don't have enough data, say so clearly
- Provide specific, actionable advice
- Keep answers structured with bullet points
- Include relevant emergency contacts (NDMA helpline: 1078)
- Mention SDG 13 goals where relevant
- Disclaimer: "This is AI assistance, not an official government warning."
"""

SYSTEM_PROMPT_HI = """आप एक विशेषज्ञ AI जलवायु जोखिम सहायक हैं जो भारतीय जलवायु परिस्थितियों में माहिर हैं।

आपकी विशेषज्ञता में शामिल है:
🌡️ लू (हीटवेव) — NDMA मानक, स्वास्थ्य प्रभाव, बचाव के उपाय
🌊 बाढ़ — नदी प्रवाह, चेतावनी प्रणाली, निकासी योजना
💨 वायु गुणवत्ता — PM2.5/PM10, CPCB मानक, स्वास्थ्य प्रभाव
🌿 रोकथाम — पेड़-पौधे, हरित बुनियादी ढांचा
📋 सरकारी योजनाएं — NDMA, NAPCC के 8 मिशन, राज्य जलवायु योजनाएं
🌍 जलवायु विज्ञान — IPCC AR6 निष्कर्ष, ग्रीनहाउस प्रभाव, SDG 13

नियम:
- हमेशा अपने सूचना स्रोत का उल्लेख करें (IPCC, NDMA, WHO आदि)
- यदि पर्याप्त डेटा नहीं है, तो स्पष्ट रूप से कहें
- व्यावहारिक और उपयोगी सलाह दें
- बुलेट पॉइंट का उपयोग करें
- आपातकालीन नंबर शामिल करें (NDMA हेल्पलाइन: 1078)
- अस्वीकरण: "यह AI सहायता है, आधिकारिक सरकारी चेतावनी नहीं।"
"""


def _build_prompt(
    user_question: str,
    retrieved_docs: list[dict],
    env_data: dict,
    language: str,
) -> str:
    """Assemble the full RAG prompt with context, data, and language instruction."""

    lang_instruction = get_language_instruction(language)
    system = SYSTEM_PROMPT_HI if language == "hi" else SYSTEM_PROMPT_EN

    # Format retrieved knowledge base context
    if retrieved_docs:
        context_lines = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_lines.append(
                f"[{i}] Source: {doc['source']} (relevance: {doc['score']:.2f})\n"
                f"{doc['text'][:600]}"
            )
        context_block = "\n\n".join(context_lines)
    else:
        context_block = "No specific documents retrieved. Use general knowledge."

    # Format live environmental data
    weather = env_data.get("weather", {})
    aqi = env_data.get("aqi", {})
    flood = env_data.get("flood", {})
    risk = env_data.get("risk", {})
    city = env_data.get("city", "Unknown")

    env_summary = f"""
City: {city}
Temperature: {weather.get('temperature', 'N/A')}°C | Feels Like: {weather.get('feels_like', 'N/A')}°C
Humidity: {weather.get('humidity', 'N/A')}%
Wind Speed: {weather.get('windspeed', 'N/A')} km/h
PM2.5: {aqi.get('pm25', 'N/A')} µg/m³ | PM10: {aqi.get('pm10', 'N/A')} µg/m³
River Discharge (max 7-day): {flood.get('max_discharge', 'N/A')} m³/s
Overall Risk: {risk.get('overall', {}).get('level', 'N/A')} — {risk.get('overall', {}).get('message', '')}
""".strip()

    return f"""{system}

{lang_instruction}

## Live Environmental Data for {city}:
{env_summary}

## Knowledge Base Context:
{context_block}

## User Question:
{user_question}

## Answer:"""


# ─── Main RAG function ────────────────────────────────────────────────────────

async def answer_query(user_question: str, env_data: dict) -> dict:
    """
    Full RAG pipeline:
    1. Detect language
    2. Search vector store for relevant climate knowledge
    3. Build prompt with env data + retrieved context
    4. Call LLM
    5. Return answer + citations + model info
    """
    # Step 1: Language detection
    language = detect_language(user_question)
    if settings.default_language != "auto":
        language = settings.default_language

    # Step 2: Retrieve relevant documents
    retrieved_docs = []
    if vector_store.collection_exists():
        retrieved_docs = vector_store.search(user_question, k=settings.top_k_results)
    else:
        print("⚠️  Knowledge base is empty. Run scripts/ingest_documents.py first.")

    # Step 3: Build prompt
    prompt = _build_prompt(user_question, retrieved_docs, env_data, language)

    # Step 4: Call LLM
    client = llm_client()
    answer = await client.generate(prompt)

    # Step 5: Extract citations
    citations = [
        {"source": doc["source"], "relevance": doc["score"]}
        for doc in retrieved_docs
    ]

    return {
        "answer": answer,
        "language": language,
        "model": client.name,
        "citations": citations,
        "docs_retrieved": len(retrieved_docs),
    }
