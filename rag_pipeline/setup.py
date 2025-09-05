"""
Setup script for the YouTube Video Analyzer RAG Pipeline

This script handles:
1. Installing Python dependencies
2. Setting up the vector database
3. Processing existing analysis results
4. Initializing the RAG system
"""

import subprocess
import sys
import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables robustly from project root and CWD
_here = Path(__file__).resolve().parent
_project_root = _here.parent
load_dotenv(_project_root / 'GEMINI_API_KEY.env')
load_dotenv(_project_root / '.env')
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')  # Also load from .env as fallback

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

def install_dependencies():
    """Install required Python packages."""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        sys.exit(1)
    
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def check_environment():
    """Check environment variables."""
    gemini_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
    
    if not gemini_key:
        print("⚠️  GEMINI_API_KEY not found in environment variables")
        print("Please set GEMINI_API_KEY in your .env file or environment")
        return False
    
    print("✅ Gemini API key found")
    return True

def setup_directories():
    """Create necessary directories."""
    directories = [
        "analysis-results",
        "chroma_db",
        "temp"
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        print(f"📁 Directory created/verified: {directory}")

def initialize_vector_store():
    """Initialize the vector store with existing analysis results."""
    try:
        # Import here to avoid issues if dependencies aren't installed yet
        from document_processor import DocumentProcessor
        from vector_store import VectorStoreManager
        
        print("🔧 Initializing vector store...")
        
        # Process documents
        processor = DocumentProcessor()
        documents = processor.process_all_results()
        
        if not documents:
            print("⚠️  No analysis results found to process")
            print("Please analyze some videos first using the TypeScript analyzer")
            return False
        
        # Initialize vector store
        vector_manager = VectorStoreManager()
        
        # Clear existing data and add new documents
        vector_manager.reset_collection()
        vector_manager.add_documents(documents)
        
        # Get stats
        stats = vector_manager.get_collection_stats()
        doc_stats = processor.get_stats(documents)
        
        print("✅ Vector store initialized successfully")
        print(f"📊 Statistics:")
        print(f"   - Total documents: {stats.get('document_count', 0)}")
        print(f"   - Total videos: {doc_stats.get('total_videos', 0)}")
        print(f"   - Average chunk size: {doc_stats.get('average_chunk_size', 0):.0f} characters")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please ensure all dependencies are installed")
        return False
    except Exception as e:
        print(f"❌ Error initializing vector store: {e}")
        return False

def test_rag_system():
    """Test the RAG system with a sample question."""
    try:
        from document_processor import DocumentProcessor
        from vector_store import VectorStoreManager
        from rag_chain import RAGChain
        
        print("🧪 Testing RAG system...")
        
        # Initialize components
        processor = DocumentProcessor()
        vector_manager = VectorStoreManager()
        
        # Check if vector store has data
        stats = vector_manager.get_collection_stats()
        if stats.get("document_count", 0) == 0:
            print("⚠️  No documents in vector store for testing")
            return False
        
        # Initialize RAG chain
        rag_chain = RAGChain(vector_manager)
        
        # Test with a simple question
        test_question = "What is this video about?"
        response = rag_chain.ask_question(test_question, k=2, include_sources=False)
        
        if response["success"]:
            print("✅ RAG system test successful")
            print(f"   Test question: {test_question}")
            print(f"   Answer length: {len(response['answer'])} characters")
        else:
            print(f"❌ RAG system test failed: {response.get('error', 'Unknown error')}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing RAG system: {e}")
        return False

def create_env_template():
    """Create a .env template file if it doesn't exist."""
    env_file = Path(".env")
    env_template = Path(".env.template")
    
    template_content = """# YouTube Video Analyzer Environment Variables

# Google Gemini API Key (required)
# Get your key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Alternative variable name (either GEMINI_API_KEY or GOOGLE_API_KEY works)
# GOOGLE_API_KEY=your_gemini_api_key_here

# Optional: Custom embedding model
# EMBEDDING_MODEL=nomic-ai/nomic-embed-text-v1

# Optional: Custom vector store settings
# CHROMA_PERSIST_DIR=./chroma_db
# COLLECTION_NAME=youtube_video_analysis
"""
    
    if not env_file.exists():
        if not env_template.exists():
            env_template.write_text(template_content)
            print(f"📝 Created environment template: {env_template}")
        
        print("⚠️  .env file not found")
        print(f"Please copy {env_template} to .env and add your API keys")

def main():
    """Main setup function."""
    print("🚀 YouTube Video Analyzer RAG Pipeline Setup")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Create .env template if needed
    create_env_template()
    
    # Check environment
    if not check_environment():
        print("\n⚠️  Setup cannot continue without proper environment configuration")
        print("Please set up your .env file and run this script again")
        return
    
    # Install dependencies
    install_dependencies()
    
    # Setup directories
    setup_directories()
    
    # Initialize vector store
    vector_store_success = initialize_vector_store()
    
    # Test RAG system
    if vector_store_success:
        rag_test_success = test_rag_system()
    else:
        rag_test_success = False
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 Setup Summary:")
    print("✅ Python version check")
    print("✅ Dependencies installation")
    print("✅ Directory setup")
    print("✅ Vector store initialization" if vector_store_success else "❌ Vector store initialization")
    print("✅ RAG system test" if rag_test_success else "❌ RAG system test")
    
    if vector_store_success and rag_test_success:
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run the web UI: streamlit run rag_pipeline/web_ui.py")
        print("2. Or use the command line tools directly")
    else:
        print("\n⚠️  Setup completed with issues")
        print("Please check the errors above and resolve them")
        if not vector_store_success:
            print("- Ensure you have video analysis results in analysis-results/ folder")
        if not rag_test_success:
            print("- Check your Gemini API key and dependencies")

if __name__ == "__main__":
    main()