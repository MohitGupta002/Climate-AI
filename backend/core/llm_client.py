"""
LLM Client abstraction supporting:
  1. Google Gemini 2.5 Flash (primary — needs GEMINI_API_KEY)
  2. IBM Granite 3.3-8B via HuggingFace Inference API (free — needs HF_TOKEN)
  3. Mock fallback (for development without any API key)

Language detection and bilingual (Hindi/English) response prompting are handled here.
"""

import httpx
import re
from typing import Literal
from config import get_settings

settings = get_settings()

LLMModel = Literal["gemini", "granite", "mock"]


# ─── Language Detection ───────────────────────────────────────────────────────

HINDI_PATTERN = re.compile(r'[\u0900-\u097F]')

def detect_language(text: str) -> str:
    """Returns 'hi' if Hindi characters are detected, else 'en'."""
    return "hi" if HINDI_PATTERN.search(text) else "en"


def get_language_instruction(lang: str) -> str:
    """Return system instruction for response language."""
    if lang == "hi":
        return (
            "उपयोगकर्ता ने हिंदी में पूछा है। "
            "कृपया अपना पूरा उत्तर स्पष्ट और सरल हिंदी में दें। "
            "तकनीकी शब्दों को हिंदी में समझाएं।"
        )
    return "Respond in clear, concise English."


# ─── Gemini Client ────────────────────────────────────────────────────────────

class GeminiClient:
    """Google Gemini via official SDK (google-generativeai 0.5.x)."""

    def __init__(self):
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not set in .env")
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        # gemini-2.5-flash is the fast free-tier model available in the environment
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    async def generate(self, prompt: str) -> str:
        import asyncio
        loop = asyncio.get_event_loop()
        # Gemini SDK is sync — run in executor to avoid blocking
        response = await loop.run_in_executor(
            None, lambda: self.model.generate_content(prompt)
        )
        return response.text.strip()

    @property
    def name(self) -> str:
        return "gemini-2.5-flash"


# ─── IBM Granite via HuggingFace Inference API ────────────────────────────────

class GraniteHFClient:
    """
    IBM Granite 3.3-8B-Instruct via HuggingFace Inference API.
    Free tier: ~1000 requests/day with a free HF token.
    Model: ibm-granite/granite-3.3-8b-instruct
    """

    HF_API_URL = "https://api-inference.huggingface.co/models/{model}"
    MAX_NEW_TOKENS = 1024
    TEMPERATURE = 0.4

    def __init__(self):
        if not settings.huggingface_api_key:
            raise ValueError("HUGGINGFACE_API_KEY is not set in .env")
        self.api_url = self.HF_API_URL.format(model=settings.granite_model)
        self.headers = {
            "Authorization": f"Bearer {settings.huggingface_api_key}",
            "Content-Type": "application/json",
        }

    async def generate(self, prompt: str) -> str:
        """
        Calls HuggingFace text-generation endpoint.
        Granite uses chat template format: <|user|>\n...\n<|assistant|>
        """
        # Granite chat template
        formatted_prompt = (
            f"<|system|>\n"
            f"You are an AI Climate Risk Assistant. You provide accurate, factual, "
            f"and actionable climate and environmental advice.\n"
            f"<|user|>\n{prompt}\n<|assistant|>\n"
        )
        payload = {
            "inputs": formatted_prompt,
            "parameters": {
                "max_new_tokens": self.MAX_NEW_TOKENS,
                "temperature": self.TEMPERATURE,
                "return_full_text": False,
                "do_sample": True,
            },
        }
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(self.api_url, json=payload, headers=self.headers)
            response.raise_for_status()
            data = response.json()

        if isinstance(data, list) and data:
            return data[0].get("generated_text", "").strip()
        return str(data)

    @property
    def name(self) -> str:
        return settings.granite_model


# ─── Mock Client (development fallback) ──────────────────────────────────────

class MockLLMClient:
    """Returns a deterministic mock response. Used when no API keys are set."""

    async def generate(self, prompt: str) -> str:
        lang = detect_language(prompt)
        if lang == "hi":
            return (
                "🤖 **[परीक्षण मोड]** यह एक नकली प्रतिक्रिया है। "
                "वास्तविक उत्तरों के लिए कृपया `.env` में `GEMINI_API_KEY` या "
                "`HUGGINGFACE_API_KEY` सेट करें।\n\n"
                "जलवायु संबंधी किसी भी आपातकाल में NDMA हेल्पलाइन 1078 पर कॉल करें।"
            )
        return (
            "🤖 **[Test Mode]** This is a mock response. "
            "To get real AI answers, set `GEMINI_API_KEY` or `HUGGINGFACE_API_KEY` in your `.env` file.\n\n"
            "For climate emergencies, contact NDMA helpline: **1078**."
        )

    @property
    def name(self) -> str:
        return "mock"


# ─── Factory ──────────────────────────────────────────────────────────────────

def get_llm_client():
    """
    Returns the best available LLM client:
    Priority: Gemini > Granite (HuggingFace) > Mock
    """
    if settings.use_gemini:
        return GeminiClient()
    if settings.use_granite:
        return GraniteHFClient()
    print("[WARNING] No API keys found. Using MockLLMClient. Set GEMINI_API_KEY or HUGGINGFACE_API_KEY in .env")
    return MockLLMClient()


# Singleton instance
_llm_client = None

def llm_client():
    """Cached singleton LLM client."""
    global _llm_client
    if _llm_client is None:
        _llm_client = get_llm_client()
    return _llm_client
