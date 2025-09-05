"""
System Test Script for YouTube Video Analyzer with RAG

This script tests all components of the system to ensure everything works correctly.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from GEMINI_API_KEY.env
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')  # Also load from .env as fallback

def test_typescript_setup():
    """Test if TypeScript environment is set up correctly."""
    print("🧪 Testing TypeScript Setup...")
    
    # Check if package.json exists
    if not Path("package.json").exists():
        print("❌ package.json not found")
        return False
    
    # Check if node_modules exists
    if not Path("node_modules").exists():
        print("⚠️ node_modules not found. Run 'npm install' first")
        return False
    
    # Check if TypeScript files exist
    ts_files = [
        "src/analyzeVideos.ts",
        "src/ardhisasaVideoFinder.ts", 
        "src/demoArdhisasaAnalysis.ts"
    ]
    
    for ts_file in ts_files:
        if not Path(ts_file).exists():
            print(f"❌ {ts_file} not found")
            return False
    
    print("✅ TypeScript setup looks good")
    return True

def test_python_dependencies():
    """Test if Python dependencies are available."""
    print("🧪 Testing Python Dependencies...")
    
    required_packages = [
        "langchain",
        "chromadb", 
        "streamlit",
        "pandas",
        "google.generativeai"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r rag_pipeline/requirements.txt")
        return False
    
    print("✅ Python dependencies available")
    return True

def test_environment_variables():
    """Test if required environment variables are set."""
    print("🧪 Testing Environment Variables...")
    
    # Check for Gemini API key
    gemini_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
    
    if not gemini_key:
        print("❌ GEMINI_API_KEY not found")
        print("Please set GEMINI_API_KEY in your .env file")
        return False
    
    if len(gemini_key) < 20:
        print("⚠️ GEMINI_API_KEY seems too short")
        return False
    
    print("✅ Environment variables configured")
    return True

def test_directory_structure():
    """Test if required directories exist."""
    print("🧪 Testing Directory Structure...")
    
    required_dirs = [
        "src",
        "rag_pipeline", 
        "analysis-results"
    ]
    
    for directory in required_dirs:
        if not Path(directory).exists():
            print(f"❌ Directory {directory} not found")
            return False
    
    print("✅ Directory structure correct")
    return True

def test_analysis_results():
    """Test if there are any analysis results to process."""
    print("🧪 Testing Analysis Results...")
    
    results_dir = Path("analysis-results")
    
    if not results_dir.exists():
        print("❌ analysis-results directory not found")
        return False
    
    json_files = list(results_dir.glob("*.json"))
    
    if not json_files:
        print("⚠️ No analysis result files found")
        print("Run 'npm start' to analyze some videos first")
        return False
    
    print(f"✅ Found {len(json_files)} analysis result files")
    
    # Test loading one file
    try:
        with open(json_files[0], 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if 'results' in data or 'analysis' in data:
            print("✅ Analysis result format looks correct")
            return True
        else:
            print("⚠️ Analysis result format may be incorrect")
            return False
            
    except Exception as e:
        print(f"❌ Error reading analysis result: {e}")
        return False

def test_python_modules():
    """Test if our Python modules can be imported."""
    print("🧪 Testing Python Modules...")
    
    # Add current directory to path
    sys.path.insert(0, str(Path.cwd()))
    
    modules_to_test = [
        "rag_pipeline.document_processor",
        "rag_pipeline.vector_store",
        "rag_pipeline.rag_chain"
    ]
    
    for module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {module_name} imports successfully")
        except ImportError as e:
            print(f"❌ {module_name} failed to import: {e}")
            return False
    
    print("✅ All Python modules import successfully")
    return True

def test_document_processing():
    """Test document processing functionality."""
    print("🧪 Testing Document Processing...")
    
    try:
        from rag_pipeline.document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        results = processor.load_analysis_results()
        
        if not results:
            print("⚠️ No analysis results to process")
            return False
        
        documents = processor.process_all_results()
        
        if not documents:
            print("❌ No documents created from analysis results")
            return False
        
        stats = processor.get_stats(documents)
        
        print(f"✅ Processed {stats['total_documents']} documents from {stats['total_videos']} videos")
        return True
        
    except Exception as e:
        print(f"❌ Document processing failed: {e}")
        return False

def test_vector_store():
    """Test vector store functionality."""
    print("🧪 Testing Vector Store...")
    
    try:
        from rag_pipeline.vector_store import VectorStoreManager
        
        vector_manager = VectorStoreManager()
        stats = vector_manager.get_collection_stats()
        
        print(f"✅ Vector store initialized: {stats.get('document_count', 0)} documents")
        return True
        
    except Exception as e:
        print(f"❌ Vector store test failed: {e}")
        return False

def run_complete_test():
    """Run all tests and provide summary."""
    print("🚀 YouTube Video Analyzer System Test")
    print("=" * 50)
    
    tests = [
        ("TypeScript Setup", test_typescript_setup),
        ("Python Dependencies", test_python_dependencies), 
        ("Environment Variables", test_environment_variables),
        ("Directory Structure", test_directory_structure),
        ("Analysis Results", test_analysis_results),
        ("Python Modules", test_python_modules),
        ("Document Processing", test_document_processing),
        ("Vector Store", test_vector_store)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Run 'npm start' to analyze videos (if not done)")
        print("2. Run 'streamlit run rag_pipeline/web_ui.py' to start web interface")
    else:
        print(f"\n⚠️ {total - passed} test(s) failed. Please resolve the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_complete_test()
    sys.exit(0 if success else 1)