"""
Streamlit Web UI for YouTube Video Analyzer with RAG

This module provides an interactive web interface for:
1. Adding YouTube video URLs for analysis
2. Querying analyzed video content using RAG
3. Viewing analysis results and sources
"""

import streamlit as st
import pandas as pd
import json
import os
import sys
import asyncio
import subprocess
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables robustly from project root and CWD
_here = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
load_dotenv(os.path.join(_project_root, 'GEMINI_API_KEY.env'))
load_dotenv(os.path.join(_project_root, '.env'))
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')  # Also load from .env as fallback

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

try:
    from rag_pipeline.document_processor import DocumentProcessor
    from rag_pipeline.vector_store import VectorStoreManager  
    from rag_pipeline.rag_chain import RAGChain
except ImportError as e:
    st.error(f"Import error: {e}")
    st.error("Please ensure all dependencies are installed: pip install -r rag_pipeline/requirements.txt")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="YouTube Video Analyzer with RAG",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.section-header {
    font-size: 1.5rem;
    font-weight: bold;
    color: #2e8b57;
    margin-top: 2rem;
    margin-bottom: 1rem;
}
.info-box {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 1rem 0;
}
.source-box {
    background-color: #e8f4f8;
    padding: 1rem;
    border-left: 4px solid #1f77b4;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_rag_system():
    """Initialize the RAG system components."""
    try:
        # Ensure an asyncio event loop exists in this Streamlit runner thread
        try:
            import asyncio
            try:
                asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except Exception:
            pass

        processor = DocumentProcessor()
        vector_manager = VectorStoreManager()
        
        # Check if vector store has data
        stats = vector_manager.get_collection_stats()
        
        if stats.get("document_count", 0) == 0:
            st.warning("No documents in vector store. Please add some video analyses first.")
            return processor, vector_manager, None
        
        rag_chain = RAGChain(vector_manager)
        return processor, vector_manager, rag_chain
    except Exception as e:
        st.error(f"Error initializing RAG system: {e}")
        return None, None, None

def run_video_analysis(video_urls: List[str]) -> bool:
    """Run video analysis using the TypeScript analyzer and index results."""
    try:
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        temp_file = os.path.join(project_root, "temp_video_urls.json")
        # Write URLs file for TS script to consume
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump({"urls": video_urls}, f)

        # Execute Node analyzer (npm start runs src/analyzeVideos.ts)
        st.info("Starting video analysis with Node (this may take a while)...")
        run_attempts = []

        def run_cmd(cmd, use_shell):
            try:
                return subprocess.run(
                    cmd,
                    cwd=project_root,
                    capture_output=True,
                    text=True,
                    shell=use_shell,
                )
            except FileNotFoundError as e:
                # Command binary not found (e.g., npm not in PATH)
                return subprocess.CompletedProcess(cmd, returncode=127, stdout='', stderr=str(e))

        # Try a few strategies to execute the analyzer on Windows
        commands = [
            ("npm run --silent start", True),
            ("npx --yes ts-node src/analyzeVideos.ts", True),
            ([os.path.join(project_root, "node_modules", ".bin", "ts-node.cmd"), os.path.join(project_root, "src", "analyzeVideos.ts")], False),
            ([os.path.join(project_root, "node_modules", ".bin", "ts-node"), os.path.join(project_root, "src", "analyzeVideos.ts")], False),
        ]

        proc = None
        for cmd, use_shell in commands:
            proc = run_cmd(cmd, use_shell)
            run_attempts.append((cmd, proc.returncode, proc.stdout, proc.stderr))
            if proc.returncode == 0:
                break

        if proc is None or proc.returncode != 0:
            st.error("Video analysis failed. Tried multiple commands. See logs below.")
            for idx, (cmd, code, out, err) in enumerate(run_attempts, 1):
                st.markdown(f"Attempt {idx}: {cmd} (exit {code})")
                if out:
                    st.code(out)
                if err:
                    st.code(err)
            st.info("Troubleshooting: Ensure Node.js and npm are installed and available in PATH for the Streamlit process.")
            st.info("You can also run 'npm install' in the project root, then retry.")
            return False
        else:
            st.success("Video analysis completed. Indexing results...")

        # Index results into vector store
        from rag_pipeline.document_processor import DocumentProcessor
        from rag_pipeline.vector_store import VectorStoreManager
        processor = DocumentProcessor()
        documents = processor.process_all_results()
        if not documents:
            st.warning("No analysis results found to process after analysis.")
            return False
        vector_manager = VectorStoreManager()
        vector_manager.reset_collection()
        vector_manager.add_documents(documents)
        st.success("Indexing complete.")
        # Reload app state so the RAG chain initializes with the new docs
        try:
            import streamlit as _st
            _st.rerun()
        except Exception:
            pass
        return True
    except Exception as e:
        st.error(f"Error running video analysis: {e}")
        return False

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🎬 YouTube Video Analyzer with RAG</h1>', unsafe_allow_html=True)
    
    # Initialize RAG system
    processor, vector_manager, rag_chain = initialize_rag_system()
    
    if not processor:
        st.error("Failed to initialize the system. Please check your setup.")
        return
    
    # Sidebar
    st.sidebar.title("📋 Navigation")
    page = st.sidebar.selectbox(
        "Select a page:",
        ["🏠 Home", "📹 Add Videos", "❓ Ask Questions", "📊 Analysis Results", "⚙️ System Status"]
    )
    
    if page == "🏠 Home":
        show_home_page()
    elif page == "📹 Add Videos":
        show_add_videos_page()
    elif page == "❓ Ask Questions":
        show_questions_page(rag_chain)
    elif page == "📊 Analysis Results":
        show_results_page(processor)
    elif page == "⚙️ System Status":
        show_status_page(processor, vector_manager)

def show_home_page():
    """Show the home page with instructions."""
    
    st.markdown('<h2 class="section-header">Welcome to YouTube Video Analyzer</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    This application provides a complete pipeline for analyzing YouTube videos using AI and enabling intelligent querying through RAG (Retrieval-Augmented Generation).
    
    ## 🚀 Features
    
    - **Video Analysis**: Extract comprehensive information from YouTube videos using Google Gemini AI
    - **RAG Pipeline**: Query analyzed content using advanced retrieval and generation techniques  
    - **Vector Search**: Find relevant information across all analyzed videos
    - **Interactive Q&A**: Ask natural language questions about video content
    - **Batch Processing**: Analyze multiple videos efficiently
    
    ## 📖 How to Use
    
    1. **📹 Add Videos**: Go to the "Add Videos" page to input YouTube URLs for analysis
    2. **❓ Ask Questions**: Use the "Ask Questions" page to query the analyzed content
    3. **📊 View Results**: Check the "Analysis Results" page to see all processed videos
    4. **⚙️ Check Status**: Monitor system status and statistics
    
    ## 🛠️ Technology Stack
    
    - **Video Analysis**: Google Gemini 2.5 Flash
    - **Embeddings**: Nomic AI embeddings  
    - **Vector Database**: Chroma
    - **Framework**: LangChain
    - **Interface**: Streamlit
    - **Language**: Python + TypeScript
    """)
    
    # Quick stats
    if os.path.exists("analysis-results"):
        files = [f for f in os.listdir("analysis-results") if f.endswith('.json')]
        st.markdown(f"📈 **Current Status**: {len(files)} analysis files found")

def show_add_videos_page():
    """Show the page for adding videos to analyze."""
    
    st.markdown('<h2 class="section-header">📹 Add YouTube Videos for Analysis</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Enter YouTube Video URLs")
        
        # Single URL input
        single_url = st.text_input(
            "Single Video URL:",
            placeholder="https://www.youtube.com/watch?v=VIDEO_ID"
        )
        
        # Multiple URLs input
        st.markdown("#### Or enter multiple URLs (one per line):")
        multi_urls = st.text_area(
            "Multiple URLs:",
            height=200,
            placeholder="https://www.youtube.com/watch?v=VIDEO_ID_1\nhttps://www.youtube.com/watch?v=VIDEO_ID_2\nhttps://www.youtube.com/watch?v=VIDEO_ID_3"
        )
        
        # File upload for URLs
        uploaded_file = st.file_uploader(
            "Or upload a text file with URLs:",
            type=['txt', 'csv']
        )
    
    with col2:
        st.markdown('<div class="info-box">', unsafe_allow_html=True)
        st.markdown("""
        ### 📝 Instructions
        
        **Supported URL formats:**
        - `https://www.youtube.com/watch?v=VIDEO_ID`
        - `https://youtu.be/VIDEO_ID`
        
        **Multiple URLs:**
        - Enter one URL per line
        - Or upload a text file
        
        **Analysis Process:**
        1. URLs are validated
        2. Videos are analyzed using AI
        3. Results are saved as JSON
        4. Content is indexed for search
        
        **Note:** Analysis may take several minutes per video.
        """)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Process URLs
    urls_to_process = []
    
    if single_url:
        urls_to_process.append(single_url.strip())
    
    if multi_urls:
        urls_to_process.extend([url.strip() for url in multi_urls.split('\n') if url.strip()])
    
    if uploaded_file:
        content = uploaded_file.read().decode('utf-8')
        urls_to_process.extend([url.strip() for url in content.split('\n') if url.strip()])
    
    # Remove duplicates while preserving order
    urls_to_process = list(dict.fromkeys(urls_to_process))
    
    # Validate URLs
    valid_urls = []
    invalid_urls = []
    
    for url in urls_to_process:
        if 'youtube.com' in url or 'youtu.be' in url:
            valid_urls.append(url)
        else:
            invalid_urls.append(url)
    
    # Display validation results
    if urls_to_process:
        st.markdown("### 🔍 URL Validation Results")
        
        if valid_urls:
            st.success(f"✅ {len(valid_urls)} valid YouTube URLs found")
            with st.expander("View valid URLs"):
                for i, url in enumerate(valid_urls, 1):
                    st.write(f"{i}. {url}")
        
        if invalid_urls:
            st.error(f"❌ {len(invalid_urls)} invalid URLs found")
            with st.expander("View invalid URLs"):
                for i, url in enumerate(invalid_urls, 1):
                    st.write(f"{i}. {url}")
    
    # Analysis button
    if valid_urls:
        if st.button("🚀 Start Video Analysis", type="primary"):
            st.markdown("### 📊 Analysis Progress")
            with st.spinner("Analyzing videos and indexing results. This may take a while..."):
                ok = run_video_analysis(valid_urls)
            if not ok:
                st.error("Video analysis or indexing failed. See logs above.")

def show_questions_page(rag_chain):
    """Show the page for asking questions about analyzed videos."""
    
    st.markdown('<h2 class="section-header">❓ Ask Questions About Video Content</h2>', unsafe_allow_html=True)
    
    if not rag_chain:
        st.warning("⚠️ RAG system not available. Please ensure videos have been analyzed and indexed.")
        st.info("Go to the 'Add Videos' page to analyze some YouTube videos first.")
        return
    
    # Small indicator for current vector store status
    try:
        stats = rag_chain.vector_store_manager.get_collection_stats()
        col_s_a, col_s_b = st.columns([1, 2])
        with col_s_a:
            st.metric("Indexed documents", stats.get("document_count", 0))
        with col_s_b:
            st.caption(
                f"Collection: {stats.get('collection_name','N/A')} • DB: {stats.get('persist_directory','<in-memory>')}"
            )
    except Exception as e:
        st.caption(f"Vector store status unavailable: {e}")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Question input
        st.markdown("### 💬 Ask Your Question")
        question = st.text_area(
            "Enter your question:",
            height=100,
            placeholder="e.g., How do I create an account? What are the steps to add a property? What documents are required?"
        )
        
        # Advanced options
        with st.expander("🔧 Advanced Options"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                num_sources = st.slider("Number of sources to retrieve:", 1, 10, 5)
                include_sources = st.checkbox("Include source information", value=True)
            
            with col_b:
                video_filter = st.text_input("Filter by video ID (optional):")
                url_filter = st.text_input("Filter by URL contains (optional):")
    
    with col2:
        st.markdown('<div class="info-box">', unsafe_allow_html=True)
        st.markdown("""
        ### 💡 Tips for Better Results
        
        **Ask specific questions:**
        - "How do I create an account?"
        - "What documents are needed?"
        - "What are the payment methods?"
        
        **Use natural language:**
        - "Show me the steps for..."
        - "What is the process to..."
        - "How can I..."
        
        **Explore topics:**
        - "Tell me about..."
        - "Explain the requirements for..."
        - "What are the different types of..."
        """)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Process question
    if st.button("🔍 Get Answer", type="primary") and question.strip():
        
        with st.spinner("🤔 Thinking... Searching through video content..."):
            
            # Choose between regular and filtered search
            if video_filter or url_filter:
                response = rag_chain.ask_with_filter(
                    question=question,
                    video_id=video_filter if video_filter else None,
                    url_contains=url_filter if url_filter else None,
                    k=num_sources
                )
            else:
                response = rag_chain.ask_question(
                    question=question,
                    k=num_sources,
                    include_sources=include_sources
                )
        
        # Display results
        st.markdown("### 🎯 Answer")
        
        if response["success"]:
            # Main answer
            st.markdown('<div class="info-box">', unsafe_allow_html=True)
            st.markdown(response["answer"])
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Sources
            if include_sources and "sources" in response and response["sources"]:
                st.markdown(f"### 📚 Sources ({response['num_sources']} documents)")
                
                for i, source in enumerate(response["sources"], 1):
                    with st.expander(f"Source {i}: {source.get('url', 'Unknown URL')}"):
                        st.markdown('<div class="source-box">', unsafe_allow_html=True)
                        
                        col_s1, col_s2 = st.columns([1, 1])
                        
                        with col_s1:
                            st.markdown(f"**Video URL:** {source.get('url', 'N/A')}")
                            st.markdown(f"**Video ID:** {source.get('video_id', 'N/A')}")
                        
                        with col_s2:
                            st.markdown(f"**Timestamp:** {source.get('timestamp', 'N/A')}")
                            st.markdown(f"**Chunk:** {source.get('chunk_id', 0) + 1}")
                        
                        st.markdown("**Content Preview:**")
                        st.text(source.get('chunk_content', ''))
                        
                        st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.error(f"❌ Error: {response.get('error', 'Unknown error occurred')}")
    
    # Sample questions
    st.markdown("### 🎯 Sample Questions to Try")
    
    sample_questions = [
        "How do I create an account on the platform?",
        "What are the steps to add a property?", 
        "What documents are required for verification?",
        "How do I make payments?",
        "What are the common issues and solutions?",
        "Tell me about the login process",
        "Explain the property search feature"
    ]
    
    cols = st.columns(2)
    for i, sample_q in enumerate(sample_questions):
        with cols[i % 2]:
            if st.button(f"💬 {sample_q}", key=f"sample_{i}"):
                st.rerun()

def show_results_page(processor):
    """Show the page displaying analysis results."""
    
    st.markdown('<h2 class="section-header">📊 Video Analysis Results</h2>', unsafe_allow_html=True)
    
    # Load analysis results
    results = processor.load_analysis_results()
    
    if not results:
        st.warning("📭 No analysis results found.")
        st.info("Go to the 'Add Videos' page to analyze some YouTube videos first.")
        return
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    
    total_videos = len(results)
    successful_analyses = len([r for r in results if 'analysis' in r])
    failed_analyses = len([r for r in results if 'error' in r])
    
    with col1:
        st.metric("Total Videos", total_videos)
    with col2:
        st.metric("Successful", successful_analyses)
    with col3:
        st.metric("Failed", failed_analyses)
    with col4:
        if total_videos > 0:
            success_rate = (successful_analyses / total_videos) * 100
            st.metric("Success Rate", f"{success_rate:.1f}%")
    
    # Results table
    st.markdown("### 📋 Analysis Results")
    
    # Prepare data for table
    table_data = []
    for result in results:
        table_data.append({
            "URL": result.get('url', 'N/A'),
            "Status": "✅ Success" if 'analysis' in result else "❌ Failed",
            "Timestamp": result.get('timestamp', 'N/A'),
            "Source File": result.get('source_file', 'N/A'),
            "Error": result.get('error', 'N/A') if 'error' in result else 'None'
        })
    
    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True)
    
    # Individual result viewer
    st.markdown("### 🔍 View Individual Results")
    
    # Create a selectbox with video URLs
    video_options = [f"{i+1}. {r.get('url', 'Unknown URL')}" for i, r in enumerate(results)]
    
    if video_options:
        selected_video = st.selectbox("Select a video to view:", video_options)
        
        if selected_video:
            # Extract the index
            video_index = int(selected_video.split('.')[0]) - 1
            selected_result = results[video_index]
            
            # Display result details
            col_r1, col_r2 = st.columns([2, 1])
            
            with col_r1:
                st.markdown("#### 📹 Video Information")
                st.text(f"URL: {selected_result.get('url', 'N/A')}")
                st.text(f"Timestamp: {selected_result.get('timestamp', 'N/A')}")
                st.text(f"Source File: {selected_result.get('source_file', 'N/A')}")
                
                if 'analysis' in selected_result:
                    st.markdown("#### 📄 Analysis Content")
                    with st.expander("View Full Analysis", expanded=True):
                        st.markdown(selected_result['analysis'])
                
                if 'error' in selected_result:
                    st.markdown("#### ❌ Error Details")
                    st.error(selected_result['error'])
            
            with col_r2:
                st.markdown("#### 📊 Actions")
                
                if 'analysis' in selected_result:
                    # Summary button
                    if st.button("📝 Generate Summary"):
                        st.info("Summary generation would happen here using the RAG chain.")
                    
                    # Download button
                    analysis_json = json.dumps(selected_result, indent=2)
                    st.download_button(
                        "💾 Download JSON",
                        analysis_json,
                        f"video_analysis_{video_index}.json",
                        "application/json"
                    )
                
                if 'error' in selected_result:
                    st.warning("This video analysis failed. You may want to retry the analysis.")

def show_status_page(processor, vector_manager):
    """Show system status and statistics."""
    
    st.markdown('<h2 class="section-header">⚙️ System Status</h2>', unsafe_allow_html=True)
    
    # System Health
    st.markdown("### 🏥 System Health")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Check analysis results
        results = processor.load_analysis_results() if processor else []
        if results:
            st.success(f"✅ Document Processor: {len(results)} analysis results loaded")
        else:
            st.warning("⚠️ Document Processor: No analysis results found")
        
        # Check vector store
        if vector_manager:
            try:
                stats = vector_manager.get_collection_stats()
                doc_count = stats.get("document_count", 0)
                if doc_count > 0:
                    st.success(f"✅ Vector Store: {doc_count} documents indexed")
                else:
                    st.warning("⚠️ Vector Store: No documents indexed")
            except Exception as e:
                st.error(f"❌ Vector Store Error: {e}")
        else:
            st.error("❌ Vector Store: Not initialized")
    
    with col2:
        # Check environment variables
        import os
        
        gemini_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        if gemini_key:
            st.success("✅ Gemini API Key: Configured")
        else:
            st.error("❌ Gemini API Key: Not found")
        
        # Check directories
        if os.path.exists("analysis-results"):
            st.success("✅ Analysis Results Directory: Exists")
        else:
            st.warning("⚠️ Analysis Results Directory: Not found")
    
    # Detailed Statistics
    if vector_manager:
        st.markdown("### 📊 Vector Store Statistics")
        
        try:
            stats = vector_manager.get_collection_stats()
            
            col_s1, col_s2, col_s3 = st.columns(3)
            
            with col_s1:
                st.metric("Documents", stats.get("document_count", 0))
            
            with col_s2:
                st.metric("Collection", stats.get("collection_name", "N/A"))
            
            with col_s3:
                st.metric("Embedding Model", stats.get("embedding_model", "N/A")[:20] + "...")
            
            # Full stats
            with st.expander("View Full Statistics"):
                st.json(stats)
                
        except Exception as e:
            st.error(f"Error getting vector store statistics: {e}")
    
    # Document Processing Statistics
    if processor and results:
        st.markdown("### 📄 Document Processing Statistics")
        
        # Process all documents to get stats
        documents = processor.process_all_results()
        doc_stats = processor.get_stats(documents)
        
        col_d1, col_d2, col_d3, col_d4 = st.columns(4)
        
        with col_d1:
            st.metric("Total Chunks", doc_stats.get("total_documents", 0))
        
        with col_d2:
            st.metric("Total Videos", doc_stats.get("total_videos", 0))
        
        with col_d3:
            avg_chunk_size = doc_stats.get("average_chunk_size", 0)
            st.metric("Avg Chunk Size", f"{avg_chunk_size:.0f} chars")
        
        with col_d4:
            chunks_per_video = doc_stats.get("chunks_per_video", 0)
            st.metric("Chunks/Video", f"{chunks_per_video:.1f}")
    
    # System Actions
    st.markdown("### 🔧 System Actions")
    
    col_a1, col_a2, col_a3 = st.columns(3)
    
    with col_a1:
        if st.button("🔄 Refresh Vector Store"):
            if processor and vector_manager:
                with st.spinner("Refreshing vector store..."):
                    documents = processor.process_all_results()
                    if documents:
                        vector_manager.reset_collection()
                        vector_manager.add_documents(documents)
                        st.success("✅ Vector store refreshed!")
                    else:
                        st.warning("No documents to add")
            else:
                st.error("System components not available")
    
    with col_a2:
        if st.button("🗑️ Clear Vector Store"):
            if vector_manager:
                if st.button("⚠️ Confirm Clear", key="confirm_clear"):
                    vector_manager.reset_collection()
                    st.success("✅ Vector store cleared!")
            else:
                st.error("Vector store not available")
    
    with col_a3:
        if st.button("📋 Generate Report"):
            st.info("System report generation would happen here.")

if __name__ == "__main__":
    main()