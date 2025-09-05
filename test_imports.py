"""
Simple import test for LangChain integrations
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables (robust to CWD)
_here = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_here, 'GEMINI_API_KEY.env'))
load_dotenv(os.path.join(_here, '.env'))
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')

def test_imports():
    """Test all the key imports we need."""
    
    print("Testing imports...")
    
    # Test basic packages
    try:
        import langchain
        print("✅ langchain imported successfully")
    except ImportError as e:
        print(f"❌ langchain failed: {e}")
    
    try:
        import streamlit
        print("✅ streamlit imported successfully")
    except ImportError as e:
        print(f"❌ streamlit failed: {e}")
    
    # Test LangChain community imports
    try:
        from langchain_community.vectorstores import Chroma
        print("✅ Chroma from langchain_community imported successfully")
    except ImportError as e:
        print(f"❌ Chroma import failed: {e}")
    
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        print("✅ HuggingFaceEmbeddings from langchain_community imported successfully")
    except ImportError as e:
        print(f"⚠️ HuggingFaceEmbeddings not available: {e}")
    
    # Test Google Gemini integration (LLM and Embeddings)
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
        print("✅ ChatGoogleGenerativeAI imported successfully")
        print("✅ GoogleGenerativeAIEmbeddings imported successfully")
    except ImportError as e:
        print(f"❌ langchain_google_genai imports failed: {e}")
    
    # Test Nomic if available
    try:
        from langchain_community.embeddings import NomicEmbeddings
        print("✅ NomicEmbeddings imported successfully")
    except ImportError as e:
        print(f"⚠️ NomicEmbeddings not available: {e}")
    
    # Test environment variables
    print("\nTesting environment variables...")
    gemini_key = os.getenv('GEMINI_API_KEY')
    nomic_key = os.getenv('NOMIC_API_KEY')
    langsmith_key = os.getenv('LANGSMITH_API_KEY')
    
    print(f"GEMINI_API_KEY: {'✅ Found' if gemini_key else '❌ Not found'}")
    print(f"NOMIC_API_KEY: {'✅ Found' if nomic_key else '❌ Not found'}")
    print(f"LANGSMITH_API_KEY: {'✅ Found' if langsmith_key else '❌ Not found'}")
    
    if gemini_key:
        print(f"GEMINI_API_KEY starts with: {gemini_key[:10]}...")
    
    return True

if __name__ == "__main__":
    test_imports()