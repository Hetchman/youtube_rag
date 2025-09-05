#!/usr/bin/env python3
"""
Quick validation script for key components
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

def validate_environment():
    """Check environment variables"""
    print("=== Environment Variables ===")
    
    keys_to_check = ['GEMINI_API_KEY', 'NOMIC_API_KEY', 'LANGSMITH_API_KEY']
    
    for key in keys_to_check:
        value = os.getenv(key)
        if value:
            print(f"✅ {key}: Found ({len(value)} chars)")
        else:
            print(f"❌ {key}: Not found")
    
    return all(os.getenv(key) for key in ['GEMINI_API_KEY'])

def validate_langchain_google():
    """Test LangChain Google Gemini integration"""
    print("\n=== LangChain Google Gemini ===")
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        print("✅ langchain_google_genai imported")
        
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key:
            try:
                llm = ChatGoogleGenerativeAI(
                    model="gemini-2.0-flash-exp",
                    google_api_key=api_key,
                    temperature=0.1
                )
                print("✅ ChatGoogleGenerativeAI initialized")
                
                # Test a simple call
                response = llm.invoke("Hello, just testing connection")
                print(f"✅ Test call successful: {response.content[:50]}...")
                return True
                
            except Exception as e:
                print(f"❌ Test call failed: {e}")
                return False
        else:
            print("❌ No GEMINI_API_KEY found")
            return False
            
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def validate_embeddings():
    """Test embeddings using Google Generative AI and Nomic if available (avoid TF/Keras)."""
    print("\n=== Embeddings ===")

    # Try Google Generative AI Embeddings first
    try:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        if api_key:
            ge = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)
            print("✅ GoogleGenerativeAIEmbeddings initialized")
            vecs = ge.embed_documents(["Hello world", "Test embedding"])
            print(f"✅ Google embeddings OK: {len(vecs)} embeddings, {len(vecs[0])} dims")
            return True
        else:
            print("⚠️ No GEMINI/GOOGLE_API_KEY found; skipping Google embeddings")
    except Exception as e:
        print(f"⚠️ Google embeddings failed: {e}")

    # Try Nomic via direct API
    try:
        from rag_pipeline.vector_store import _NomicDirectEmbeddings  # reuse the wrapper
        nomic_key = os.getenv('NOMIC_API_KEY')
        if nomic_key:
            ne = _NomicDirectEmbeddings(model="nomic-embed-text-v1", api_key=nomic_key)
            vecs = ne.embed_documents(["Hello world", "Test embedding"])
            print(f"✅ Nomic embeddings OK: {len(vecs)} embeddings, {len(vecs[0])} dims")
            return True
        else:
            print("⚠️ No NOMIC_API_KEY found; skipping Nomic embeddings")
    except Exception as e:
        print(f"⚠️ Nomic embeddings failed: {e}")

    print("❌ No embeddings backend validated")
    return False

def validate_chroma():
    """Test Chroma vector store"""
    print("\n=== Chroma Vector Store ===")
    
    try:
        from langchain_community.vectorstores import Chroma
        print("✅ Chroma imported")
        
        import chromadb
        print("✅ chromadb imported")
        
        # Test basic Chroma functionality
        from chromadb.config import Settings
        client = chromadb.PersistentClient(
            path="./test_chroma",
            settings=Settings(allow_reset=True, anonymized_telemetry=False)
        )
        print("✅ Chroma client initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Chroma test failed: {e}")
        return False

def main():
    """Run all validations"""
    print("🧪 Quick Component Validation")
    print("=" * 50)
    
    results = []
    
    results.append(("Environment", validate_environment()))
    results.append(("LangChain Google", validate_langchain_google()))
    results.append(("Embeddings", validate_embeddings()))
    results.append(("Chroma", validate_chroma()))
    
    print("\n" + "=" * 50)
    print("📊 Validation Summary")
    print("=" * 50)
    
    passed = 0
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {name}")
        if success:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} components validated")
    
    if passed == len(results):
        print("🎉 All core components working!")
    else:
        print("⚠️ Some components need attention")

if __name__ == "__main__":
    main()