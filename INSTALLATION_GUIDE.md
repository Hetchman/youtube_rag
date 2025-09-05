# YouTube Video Analyzer with RAG Pipeline - Installation & Usage Guide

## 🚀 Quick Start

This guide will help you set up the complete YouTube Video Analyzer with RAG pipeline.

## 📋 Prerequisites

### System Requirements
- **Node.js**: Version 16 or higher
- **Python**: Version 3.8 or higher  
- **Conda**: Miniconda or Anaconda (optional but recommended)
- **Git**: For cloning the repository

### API Keys Required
- **Google Gemini API Key**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)

## 🛠️ Installation Steps

### Step 1: Environment Setup

#### Option A: Using Conda (Recommended)
```bash
# Activate your geoai environment
conda activate geoai

# Or create a new environment
conda create -n youtube-analyzer python=3.10
conda activate youtube-analyzer
```

#### Option B: Using System Python
```bash
# Ensure you have Python 3.8+
python --version
```

### Step 2: Install Node.js Dependencies

```bash
# Install TypeScript dependencies
npm install

# Verify installation
npm run dev --help
```

### Step 3: Set up Environment Variables

1. **Copy the environment template:**
```bash
cp .env.template .env
```

2. **Edit .env file and add your API key:**
```
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### Step 4: Install Python Dependencies

#### Option A: Automatic Setup (Recommended)
```bash
# Run the setup script
python rag_pipeline/setup.py
```

#### Option B: Manual Setup
```bash
# Install Python packages
pip install -r rag_pipeline/requirements.txt

# Create necessary directories
mkdir -p analysis-results chroma_db temp
```

### Step 5: Verify Installation

```bash
# Test the TypeScript analyzer
npm start

# Test the Python RAG pipeline
python rag_pipeline/setup.py
```

## 🎬 Usage Guide

### Phase 1: Analyze YouTube Videos

#### Method 1: Using the TypeScript Analyzer

1. **Edit the video URLs:**
```typescript
// Edit src/analyzeVideos.ts
const videoUrls = [
    'https://www.youtube.com/watch?v=VIDEO_ID_1',
    'https://www.youtube.com/watch?v=VIDEO_ID_2',
    // Add your YouTube URLs here
];
```

2. **Enable batch processing:**
```typescript
// In the main() function, uncomment these lines:
const results = await analyzeVideos();
console.log('All analysis completed!', results.totalVideos, 'videos processed');
```

3. **Run the analysis:**
```bash
npm start
```

#### Method 2: Using Individual Analysis
```bash
# Analyze a single video with custom prompt
node -e "
const { analyzeVideo } = require('./dist/src/analyzeVideos');
analyzeVideo('https://www.youtube.com/watch?v=YOUR_VIDEO_ID', 'Custom prompt here');
"
```

### Phase 2: Set up RAG Pipeline

#### Initialize the Vector Database
```bash
# Process analysis results and create vector database
python rag_pipeline/setup.py
```

#### Verify RAG Setup
```bash
# Test the RAG system
python -c "
from rag_pipeline.rag_chain import *
from rag_pipeline.vector_store import VectorStoreManager
vm = VectorStoreManager()
print('Vector store stats:', vm.get_collection_stats())
"
```

### Phase 3: Use the Web Interface

#### Start the Web UI
```bash
# Launch Streamlit web interface
streamlit run rag_pipeline/web_ui.py
```

#### Access the Interface
1. Open your browser to `http://localhost:8501`
2. Navigate through the different pages:
   - **🏠 Home**: Overview and instructions
   - **📹 Add Videos**: Input YouTube URLs for analysis
   - **❓ Ask Questions**: Query the analyzed content
   - **📊 Analysis Results**: View processed videos
   - **⚙️ System Status**: Monitor system health

### Phase 4: Query Your Content

#### Using the Web Interface
1. Go to the "Ask Questions" page
2. Type your question in natural language
3. Get AI-powered answers with sources

#### Using Python Directly
```python
from rag_pipeline.rag_chain import RAGChain
from rag_pipeline.vector_store import VectorStoreManager

# Initialize
vector_manager = VectorStoreManager()
rag_chain = RAGChain(vector_manager)

# Ask a question
response = rag_chain.ask_question("How do I create an account?")
print(response['answer'])
```

## 🔧 Advanced Configuration

### Custom Embedding Models

Edit `rag_pipeline/vector_store.py`:
```python
# Change the embedding model
embedding_model = "sentence-transformers/all-MiniLM-L6-v2"  # Faster
# or
embedding_model = "nomic-ai/nomic-embed-text-v1"  # Better quality
```

### Custom Prompts

Edit the prompt in `rag_pipeline/rag_chain.py`:
```python
template = """Your custom RAG prompt template here...
Context: {context}
Question: {question}
Answer:"""
```

### Batch Video Processing

Create a text file with URLs and process them:
```python
# create_batch.py
urls = [
    "https://www.youtube.com/watch?v=VIDEO1",
    "https://www.youtube.com/watch?v=VIDEO2",
    # ... more URLs
]

from src.analyzeVideos import analyzeVideos
results = analyzeVideos(urls)
```

## 🐛 Troubleshooting

### Common Issues

#### 1. "GEMINI_API_KEY not found"
```bash
# Check your .env file
cat .env

# Or set environment variable directly
export GEMINI_API_KEY="your_key_here"
```

#### 2. "No documents in vector store"
```bash
# Check if analysis results exist
ls analysis-results/

# If empty, run video analysis first
npm start

# Then reinitialize vector store
python rag_pipeline/setup.py
```

#### 3. "Import errors in Python"
```bash
# Reinstall dependencies
pip install -r rag_pipeline/requirements.txt

# Or if using conda
conda install --file rag_pipeline/requirements.txt
```

#### 4. "TypeScript compilation errors"
```bash
# Clean and reinstall Node modules
rm -rf node_modules package-lock.json
npm install

# Check TypeScript compilation
npx tsc --noEmit
```

### Environment-Specific Issues

#### Windows Users
```bash
# Use Windows-style paths if needed
# Activate conda from command prompt:
# C:\Users\USERNAME\miniconda3\Scripts\activate geoai

# Or use the Anaconda prompt directly
```

#### Permission Issues
```bash
# On Unix systems, ensure write permissions
chmod +w analysis-results/
chmod +w chroma_db/
```

### Performance Optimization

#### 1. Adjust Chunk Sizes
```python
# In document_processor.py
processor = DocumentProcessor(
    chunk_size=1000,  # Smaller for faster processing
    chunk_overlap=100
)
```

#### 2. Limit Vector Store Size
```python
# In vector_store.py, add batching
vector_manager.add_documents(documents, batch_size=50)
```

#### 3. Use GPU Acceleration (if available)
```bash
# Install CUDA-enabled packages
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## 📊 Monitoring and Maintenance

### Regular Tasks

#### 1. Update Vector Database
```bash
# When you add new analysis results
python rag_pipeline/setup.py
```

#### 2. Check System Health
```bash
# Via web interface: System Status page
# Or programmatically:
python -c "
from rag_pipeline.vector_store import VectorStoreManager
vm = VectorStoreManager()
print(vm.get_collection_stats())
"
```

#### 3. Backup Analysis Results
```bash
# Backup your analysis results
tar -czf backup-$(date +%Y%m%d).tar.gz analysis-results/
```

### Performance Metrics

Monitor these metrics in the web interface:
- **Document Count**: Number of indexed chunks
- **Success Rate**: Percentage of successful analyses
- **Response Time**: Time to answer queries
- **Vector Store Size**: Database size on disk

## 🔗 Integration Examples

### API Integration
```python
# Create a simple API endpoint
from flask import Flask, request, jsonify
from rag_pipeline.rag_chain import RAGChain, VectorStoreManager

app = Flask(__name__)
rag_chain = RAGChain(VectorStoreManager())

@app.route('/ask', methods=['POST'])
def ask_question():
    question = request.json['question']
    response = rag_chain.ask_question(question)
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)
```

### Batch Processing Script
```python
# batch_analyze.py
import sys
from src.analyzeVideos import analyzeVideos

def main():
    if len(sys.argv) < 2:
        print("Usage: python batch_analyze.py urls.txt")
        return
    
    with open(sys.argv[1], 'r') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    results = analyzeVideos(urls)
    print(f"Analyzed {len(results)} videos")

if __name__ == "__main__":
    main()
```

## 📚 Additional Resources

- **LangChain Documentation**: https://python.langchain.com/
- **Streamlit Documentation**: https://docs.streamlit.io/
- **Chroma Documentation**: https://docs.trychroma.com/
- **Google Gemini API**: https://ai.google.dev/

## 🤝 Support

For issues or questions:
1. Check this troubleshooting guide
2. Review the error logs in the terminal
3. Check the web interface System Status page
4. Ensure all dependencies are properly installed

---

**Happy analyzing! 🎬✨**