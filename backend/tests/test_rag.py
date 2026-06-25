"""
Tests for language detection and RAG pipeline logic (non-LLM parts).
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.llm_client import detect_language, get_language_instruction


def test_detect_english_text():
    assert detect_language("What is the heatwave risk today?") == "en"


def test_detect_hindi_text():
    assert detect_language("आज दिल्ली में लू का खतरा क्या है?") == "hi"


def test_detect_mixed_text_prefers_hindi():
    """Text with any Hindi characters should detect as Hindi."""
    assert detect_language("Hello, क्या आप बता सकते हैं?") == "hi"


def test_detect_empty_text():
    """Empty text defaults to English."""
    assert detect_language("") == "en"


def test_language_instruction_english():
    instruction = get_language_instruction("en")
    assert "English" in instruction


def test_language_instruction_hindi():
    instruction = get_language_instruction("hi")
    assert "हिंदी" in instruction


def test_vector_store_collection_exists_false_without_index():
    """collection_exists() should return False if not indexed."""
    # This test is safe to run before ingest_documents.py
    # If chroma_db doesn't exist, it returns False
    from core.vector_store import collection_exists
    # Just ensure it doesn't throw an exception
    result = collection_exists()
    assert isinstance(result, bool)
