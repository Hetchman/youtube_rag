"""
RAG Chain using Gemini 2.5 Flash for Question Answering

This module creates a complete RAG chain that retrieves relevant context
and generates answers using Google's Gemini 2.5 Flash model.
"""

import os
from typing import List, Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import logging

# Load environment variables robustly from project root and CWD
import os as _os
_here = _os.path.dirname(_os.path.abspath(__file__))
_project_root = _os.path.abspath(_os.path.join(_here, _os.pardir))
load_dotenv(_os.path.join(_project_root, 'GEMINI_API_KEY.env'))
load_dotenv(_os.path.join(_project_root, '.env'))
load_dotenv('GEMINI_API_KEY.env')
load_dotenv('.env')  # Also load from .env as fallback

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGChain:
    """Complete RAG chain for YouTube video analysis Q&A."""
    
    def __init__(self, vector_store_manager, model_name: str = "gemini-2.0-flash-exp"):
        """
        Initialize the RAG chain.
        
        Args:
            vector_store_manager: VectorStoreManager instance
            model_name: Gemini model name to use
        """
        self.vector_store_manager = vector_store_manager
        
        # Ensure an asyncio event loop exists in this (Streamlit) thread
        try:
            import asyncio
            try:
                asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except Exception:
            pass
        
        # Initialize LangChain Google Gemini
        api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable not found")
        
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.1,
            convert_system_message_to_human=True
        )
        
        # Create custom prompt template
        self.prompt_template = self._create_prompt_template()
        
        logger.info("RAG Chain initialized successfully")
    
    def _create_prompt_template(self) -> PromptTemplate:
        """Create a custom prompt template for the RAG chain."""
        
        template = """You are an AI assistant helping users understand YouTube video content. Use the following pieces of context from video analysis to answer the user's question comprehensively.

Context from YouTube Videos:
{context}

Question: {question}

Instructions:
1. Base your answer primarily on the provided context from the video analyses
2. If the context contains relevant information, provide a detailed and helpful answer
3. Include specific details, steps, or processes mentioned in the videos when relevant
4. If multiple videos contain relevant information, synthesize the information clearly
5. If the context doesn't contain enough information to fully answer the question, clearly state what information is missing
6. Always mention which video(s) the information comes from when possible
7. Format your response with clear structure using headings and bullet points when appropriate

Answer:"""

        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    # Removed RetrievalQA dependency; retrieval will be done via VectorStoreManager
    
    def ask_question(
        self,
        question: str,
        k: int = 5,
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Ask a question and get an answer with sources.
        
        Args:
            question: The question to ask
            k: Number of relevant chunks to retrieve
            include_sources: Whether to include source documents in response
            
        Returns:
            Dictionary containing the answer and optionally source documents
        """
        try:
            # Retrieve documents via VectorStoreManager
            docs = self.vector_store_manager.similarity_search(question, k=k)

            # Create context and invoke LLM
            context = "\n\n".join([doc.page_content for doc in docs])
            prompt = self.prompt_template.format(context=context, question=question)
            answer = self.llm.invoke(prompt).content

            response = {
                "question": question,
                "answer": answer,
                "success": True
            }

            if include_sources and docs:
                sources = []
                for doc in docs:
                    source_info = {
                        "url": doc.metadata.get("url", ""),
                        "video_id": doc.metadata.get("video_id", ""),
                        "chunk_content": doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content,
                        "timestamp": doc.metadata.get("timestamp", ""),
                        "chunk_id": doc.metadata.get("chunk_id", 0)
                    }
                    sources.append(source_info)
                response["sources"] = sources
                response["num_sources"] = len(sources)

            logger.info(f"Successfully answered question: {question[:50]}...")
            return response
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return {
                "question": question,
                "answer": f"Sorry, I encountered an error while processing your question: {str(e)}",
                "success": False,
                "error": str(e)
            }
    
    def ask_with_filter(
        self,
        question: str,
        video_id: Optional[str] = None,
        url_contains: Optional[str] = None,
        k: int = 5
    ) -> Dict[str, Any]:
        """
        Ask a question with metadata filters.
        
        Args:
            question: The question to ask
            video_id: Filter by specific video ID
            url_contains: Filter by URLs containing this string
            k: Number of relevant chunks to retrieve
            
        Returns:
            Dictionary containing the filtered answer and sources
        """
        try:
            # Build filter dictionary
            filter_dict = {}
            if video_id:
                filter_dict["video_id"] = video_id
            if url_contains:
                # Note: Chroma filters work differently, this is a simplified approach
                pass
            
            # Get relevant documents with filter
            if filter_dict:
                docs = self.vector_store_manager.similarity_search(
                    question, k=k, filter_dict=filter_dict
                )
            else:
                docs = self.vector_store_manager.similarity_search(question, k=k)
            
            if not docs:
                return {
                    "question": question,
                    "answer": "No relevant information found with the specified filters.",
                    "success": True,
                    "sources": [],
                    "num_sources": 0
                }
            
            # Create context from filtered documents
            context = "\n\n".join([doc.page_content for doc in docs])
            
            # Generate answer using the LLM directly
            prompt = self.prompt_template.format(context=context, question=question)
            answer = self.llm.invoke(prompt).content
            
            # Prepare response
            sources = []
            for doc in docs:
                source_info = {
                    "url": doc.metadata.get("url", ""),
                    "video_id": doc.metadata.get("video_id", ""),
                    "chunk_content": doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content,
                    "timestamp": doc.metadata.get("timestamp", ""),
                    "chunk_id": doc.metadata.get("chunk_id", 0)
                }
                sources.append(source_info)
            
            return {
                "question": question,
                "answer": answer,
                "success": True,
                "sources": sources,
                "num_sources": len(sources),
                "filters_applied": filter_dict
            }
            
        except Exception as e:
            logger.error(f"Error with filtered question: {e}")
            return {
                "question": question,
                "answer": f"Sorry, I encountered an error while processing your filtered question: {str(e)}",
                "success": False,
                "error": str(e)
            }
    
    def get_video_summary(self, video_id: str) -> Dict[str, Any]:
        """
        Get a summary of a specific video.
        
        Args:
            video_id: The video ID to summarize
            
        Returns:
            Dictionary containing video summary
        """
        try:
            # Get all chunks for this video
            docs = self.vector_store_manager.similarity_search(
                "summary overview", k=20, filter_dict={"video_id": video_id}
            )
            
            if not docs:
                return {
                    "video_id": video_id,
                    "summary": "No analysis found for this video.",
                    "success": False
                }
            
            # Combine all content for this video
            full_content = "\n\n".join([doc.page_content for doc in docs])
            
            # Create summarization prompt
            summary_prompt = f"""Please provide a comprehensive summary of the following video analysis:

{full_content}

Create a well-structured summary that includes:
1. Main topic and purpose of the video
2. Key points and important information
3. Any step-by-step processes or procedures
4. Important tips or recommendations
5. Contact information or resources mentioned

Summary:"""
            
            summary = self.llm.invoke(summary_prompt).content
            
            return {
                "video_id": video_id,
                "url": docs[0].metadata.get("url", "") if docs else "",
                "summary": summary,
                "success": True,
                "total_chunks": len(docs)
            }
            
        except Exception as e:
            logger.error(f"Error creating video summary: {e}")
            return {
                "video_id": video_id,
                "summary": f"Error creating summary: {str(e)}",
                "success": False,
                "error": str(e)
            }


if __name__ == "__main__":
    # Test the RAG chain
    from vector_store import VectorStoreManager
    from document_processor import DocumentProcessor
    
    # Initialize components
    processor = DocumentProcessor()
    vector_manager = VectorStoreManager()
    
    # Check if we have documents in the vector store
    stats = vector_manager.get_collection_stats()
    
    if stats.get("document_count", 0) == 0:
        print("No documents in vector store. Processing documents...")
        documents = processor.process_all_results()
        if documents:
            vector_manager.add_documents(documents)
            print("Documents added to vector store")
        else:
            print("No analysis results found to process")
            exit()
    
    # Initialize RAG chain
    rag_chain = RAGChain(vector_manager)
    
    # Test questions
    test_questions = [
        "How do I create an account?",
        "What are the steps to add a property?",
        "What documents are required?",
        "How do I make payments?"
    ]
    
    print("\n" + "="*60)
    print("Testing RAG Chain")
    print("="*60)
    
    for question in test_questions:
        print(f"\nQuestion: {question}")
        print("-" * 40)
        
        response = rag_chain.ask_question(question)
        
        if response["success"]:
            print(f"Answer: {response['answer']}")
            if "sources" in response:
                print(f"\nSources ({response['num_sources']} documents):")
                for i, source in enumerate(response["sources"][:2], 1):  # Show first 2 sources
                    print(f"  {i}. Video: {source['url']}")
        else:
            print(f"Error: {response.get('error', 'Unknown error')}")
        
        print("\n" + "-"*60)