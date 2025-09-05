"""
Document Processor for YouTube Video Analysis Results

This module handles loading, processing, and chunking of video analysis results
from the analysis-results folder.
"""

import json
import os
import re
from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables robustly from project root and CWD
_here = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
load_dotenv(os.path.join(_project_root, 'GEMINI_API_KEY.env'))
load_dotenv(os.path.join(_project_root, '.env'))
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')  # Also load from .env as fallback


class DocumentProcessor:
    """Processes video analysis results into chunks suitable for RAG pipeline."""
    
    def __init__(self, chunk_size: int = 1500, chunk_overlap: int = 200):
        """
        Initialize the document processor.
        
        Args:
            chunk_size: Maximum size of each chunk
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_analysis_results(self, results_dir: str = "analysis-results") -> List[Dict[str, Any]]:
        """
        Load all analysis results from the results directory.
        
        Args:
            results_dir: Directory containing analysis JSON files
            
        Returns:
            List of analysis result dictionaries
        """
        results = []
        
        if not os.path.exists(results_dir):
            print(f"Results directory '{results_dir}' not found.")
            return results
        
        for filename in os.listdir(results_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(results_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                    # Handle both batch and single analysis formats
                    if 'results' in data:
                        # Batch format
                        for result in data['results']:
                            result['source_file'] = filename
                            results.append(result)
                    else:
                        # Single result format
                        data['source_file'] = filename
                        results.append(data)
                        
                except Exception as e:
                    print(f"Error loading {filepath}: {e}")
        
        return results
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text content.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Clean up markdown artifacts
        text = re.sub(r'\*{2,}', '**', text)
        text = re.sub(r'_{2,}', '__', text)
        
        # Fix bullet points
        text = re.sub(r'\n\s*[-*•]\s*', '\n• ', text)
        
        # Normalize line breaks
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()
    
    def extract_metadata(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from analysis result.
        
        Args:
            result: Analysis result dictionary
            
        Returns:
            Metadata dictionary
        """
        metadata = {
            'url': result.get('url', ''),
            'timestamp': result.get('timestamp', ''),
            'source_file': result.get('source_file', ''),
            'has_error': 'error' in result,
            'content_type': 'video_analysis'
        }
        
        # Extract video ID from URL
        if metadata['url']:
            video_id_match = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', metadata['url'])
            if video_id_match:
                metadata['video_id'] = video_id_match.group(1)
        
        return metadata
    
    def process_analysis_result(self, result: Dict[str, Any]) -> List[Document]:
        """
        Process a single analysis result into Document chunks.
        
        Args:
            result: Analysis result dictionary
            
        Returns:
            List of Document objects
        """
        documents = []
        
        # Skip results with errors
        if 'error' in result:
            return documents
        
        analysis_text = result.get('analysis', '')
        if not analysis_text:
            return documents
        
        # Clean the text
        cleaned_text = self.clean_text(analysis_text)
        
        # Extract metadata
        metadata = self.extract_metadata(result)
        
        # Split into chunks
        chunks = self.text_splitter.split_text(cleaned_text)
        
        # Create Document objects
        for i, chunk in enumerate(chunks):
            doc_metadata = metadata.copy()
            doc_metadata.update({
                'chunk_id': i,
                'total_chunks': len(chunks),
                'chunk_size': len(chunk)
            })
            
            documents.append(Document(
                page_content=chunk,
                metadata=doc_metadata
            ))
        
        return documents
    
    def process_all_results(self, results_dir: str = "analysis-results") -> List[Document]:
        """
        Process all analysis results into Document chunks.
        
        Args:
            results_dir: Directory containing analysis JSON files
            
        Returns:
            List of all Document objects
        """
        all_documents = []
        
        # Load all results
        results = self.load_analysis_results(results_dir)
        
        print(f"Processing {len(results)} analysis results...")
        
        # Process each result
        for result in results:
            documents = self.process_analysis_result(result)
            all_documents.extend(documents)
        
        print(f"Created {len(all_documents)} document chunks from {len(results)} videos")
        
        return all_documents
    
    def get_stats(self, documents: List[Document]) -> Dict[str, Any]:
        """
        Get statistics about processed documents.
        
        Args:
            documents: List of Document objects
            
        Returns:
            Statistics dictionary
        """
        if not documents:
            return {"total_documents": 0}
        
        total_chars = sum(len(doc.page_content) for doc in documents)
        total_videos = len(set(doc.metadata.get('video_id', '') for doc in documents))
        
        stats = {
            "total_documents": len(documents),
            "total_characters": total_chars,
            "average_chunk_size": total_chars / len(documents) if documents else 0,
            "total_videos": total_videos,
            "chunks_per_video": len(documents) / total_videos if total_videos > 0 else 0
        }
        
        return stats


if __name__ == "__main__":
    # Test the document processor
    processor = DocumentProcessor()
    documents = processor.process_all_results()
    
    stats = processor.get_stats(documents)
    print("\nDocument Processing Stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    if documents:
        print(f"\nSample chunk preview:")
        print(f"URL: {documents[0].metadata['url']}")
        print(f"Content: {documents[0].page_content[:200]}...")