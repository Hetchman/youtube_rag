"""
Vector Database Manager using Nomic/Google Embeddings and Chroma with safe fallbacks.

This module handles embedding generation with Nomic (preferred) or Google Generative AI,
stores vectors in Chroma, and falls back to an in-memory store if Chroma isn't available.
"""

import os
import shutil
import time
from typing import List, Optional, Dict, Any, Tuple
import logging

import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from langchain.docstore.document import Document
from langchain_community.vectorstores import Chroma

# Optional imports used conditionally
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
except Exception:  # keep import optional
    HuggingFaceEmbeddings = None  # type: ignore

# Try to import LangChain's official in-memory vector store
LCInMemoryVS = None
DocArrayInMemorySearch = None
try:
    from langchain_core.vectorstores import InMemoryVectorStore as _LCMem
    LCInMemoryVS = _LCMem
except Exception:
    try:
        from langchain_community.vectorstores import DocArrayInMemorySearch as _DocArray
        DocArrayInMemorySearch = _DocArray
    except Exception:
        pass

# Load environment variables from GEMINI_API_KEY.env and .env, robust to CWD
_here = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
load_dotenv(os.path.join(_project_root, 'GEMINI_API_KEY.env'))
load_dotenv(os.path.join(_project_root, '.env'))
load_dotenv('GEMINI_API_KEY.env')  # also try CWD
load_dotenv('.env')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manages vector embeddings and storage using Nomic/Google and Chroma."""

    def __init__(
        self,
        collection_name: str = "youtube_video_analysis",
        persist_directory: Optional[str] = None,
        embedding_model: str = "nomic-ai/nomic-embed-text-v1"
    ):
        """
        Initialize the vector store manager.

        Args:
            collection_name: Name of the Chroma collection
            persist_directory: Directory to persist the database. If None, will use
                a path anchored to the project root to avoid CWD-related mismatches.
            embedding_model: Preferred embedding model identifier
        """
        self.collection_name = collection_name
        # Anchor the persist directory to the project root to ensure consistency
        if not persist_directory:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
            persist_directory = os.path.join(project_root, "chroma_db")
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model

        # Create persist directory if it doesn't exist
        os.makedirs(self.persist_directory, exist_ok=True)

        # Initialize embeddings
        self.embeddings = self._initialize_embeddings()

        # Initialize Chroma client
        self.chroma_client = None
        self.vector_store = None
        self._mem_count = 0  # track docs in memory store
        self._initialize_vector_store()

    def _initialize_embeddings(self):
        """Initialize the embedding model with robust fallback order."""

        # Option 1: Try LangChain NomicEmbeddings
        nomic_api_key = os.getenv('NOMIC_API_KEY')
        if nomic_api_key:
            try:
                from langchain_community.embeddings import NomicEmbeddings  # type: ignore
                embeddings = NomicEmbeddings(
                    model="nomic-embed-text-v1",
                    nomic_api_key=nomic_api_key
                )
                logger.info("✅ Initialized Nomic embeddings via LangChain")
                self.embedding_model_name = "nomic-embed-text-v1"
                return embeddings
            except Exception as e:
                logger.warning(f"⚠️ LangChain NomicEmbeddings not available: {e}")
                # Option 1b: Direct Nomic API wrapper
                try:
                    embeddings = _NomicDirectEmbeddings(model="nomic-embed-text-v1", api_key=nomic_api_key)
                    logger.info("✅ Initialized Nomic embeddings via direct API")
                    self.embedding_model_name = "nomic-embed-text-v1"
                    return embeddings
                except Exception as e2:
                    logger.warning(f"⚠️ Direct Nomic embeddings failed: {e2}")

        # Option 2: Google Generative AI Embeddings (Gemini)
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings  # type: ignore
            api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
            if api_key:
                embeddings = GoogleGenerativeAIEmbeddings(
                    model="models/embedding-001",  # widely available embedding model
                    google_api_key=api_key
                )
                logger.info("✅ Initialized Google Generative AI embeddings")
                self.embedding_model_name = "models/embedding-001"
                return embeddings
        except Exception as e:
            logger.warning(f"⚠️ GoogleGenerativeAIEmbeddings unavailable: {e}")

        # Option 3: Local HuggingFace sentence-transformers (may pull in TF/Keras)
        if HuggingFaceEmbeddings is not None:
            try:
                embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    model_kwargs={'device': 'cpu'}
                )
                logger.info("✅ Initialized HuggingFace embeddings: all-MiniLM-L6-v2")
                self.embedding_model_name = "sentence-transformers/all-MiniLM-L6-v2"
                return embeddings
            except Exception as e:
                logger.warning(f"⚠️ Failed to load sentence-transformers model: {e}")

        # Option 4: FakeEmbeddings as last resort
        try:
            from langchain_community.embeddings import FakeEmbeddings  # type: ignore
            logger.warning("⚠️ Using FakeEmbeddings - for testing only!")
            self.embedding_model_name = "fake-embeddings"
            return FakeEmbeddings(size=384)
        except Exception:
            pass

        # If all else fails
        raise RuntimeError(
            "❌ Could not initialize any embeddings. Please set NOMIC_API_KEY or GEMINI_API_KEY, "
            "or install sentence-transformers."
        )

    def _initialize_vector_store(self):
        """Initialize the Chroma vector store, with automatic recovery and fallback."""
        # Try creating a Chroma client and store
        def _make_client(path: str):
            return chromadb.PersistentClient(
                path=path,
                settings=Settings(allow_reset=True, anonymized_telemetry=False)
            )

        try:
            self.chroma_client = _make_client(self.persist_directory)
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
                client=self.chroma_client
            )
            logger.info(f"Initialized Chroma vector store with collection: {self.collection_name}")
            return
        except Exception as e:
            msg = str(e)
            logger.error(f"Failed to initialize Chroma: {msg}")
            # If schema error or corrupted DB, reset persist directory and retry once
            should_reset = ("no such column" in msg.lower()) or ("malformed" in msg.lower()) or ("schema" in msg.lower())
            if should_reset:
                try:
                    backup_dir = f"{self.persist_directory}_backup_{int(time.time())}"
                    if os.path.isdir(self.persist_directory):
                        shutil.move(self.persist_directory, backup_dir)
                        logger.warning(f"Moved corrupted Chroma DB to: {backup_dir}")
                    os.makedirs(self.persist_directory, exist_ok=True)
                    self.chroma_client = _make_client(self.persist_directory)
                    self.vector_store = Chroma(
                        collection_name=self.collection_name,
                        embedding_function=self.embeddings,
                        persist_directory=self.persist_directory,
                        client=self.chroma_client
                    )
                    logger.info("✅ Reinitialized Chroma after reset")
                    return
                except Exception as e2:
                    logger.error(f"Retry after reset failed: {e2}")

        # Final fallback: in-memory vector store so the app still works
        self.chroma_client = None
        if LCInMemoryVS is not None:
            logger.warning("⚠️ Falling back to LangChain InMemoryVectorStore")
            try:
                # Newer API requires keyword argument
                self.vector_store = LCInMemoryVS(embedding=self.embeddings)
            except TypeError:
                # Older API accepted positional
                self.vector_store = LCInMemoryVS(self.embeddings)
        elif DocArrayInMemorySearch is not None:
            logger.warning("⚠️ Falling back to DocArrayInMemorySearch in-memory store")
            try:
                try:
                    self.vector_store = DocArrayInMemorySearch(embedding=self.embeddings)
                except TypeError:
                    self.vector_store = DocArrayInMemorySearch(self.embeddings)
            except Exception as e:
                logger.warning(f"DocArrayInMemorySearch unavailable or incompatible: {e}")
                logger.warning("⚠️ Falling back to SimpleInMemoryVectorStore")
                self.vector_store = _SimpleInMemoryVectorStore(self.embeddings, self.embedding_model_name)
        else:
            logger.warning("⚠️ Falling back to SimpleInMemoryVectorStore")
            self.vector_store = _SimpleInMemoryVectorStore(self.embeddings, self.embedding_model_name)

    def add_documents(self, documents: List[Document], batch_size: int = 100) -> None:
        """
        Add documents to the vector store in batches.

        Args:
            documents: List of Document objects to add
            batch_size: Number of documents to process in each batch
        """
        if not documents:
            logger.warning("No documents to add")
            return

        logger.info(f"Adding {len(documents)} documents to vector store...")

        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            try:
                self.vector_store.add_documents(batch)
                # Track memory doc count if applicable
                if self.chroma_client is None:
                    self._mem_count += len(batch)
                logger.info(f"Added batch {i//batch_size + 1}/{(len(documents)-1)//batch_size + 1}")
            except Exception as e:
                logger.error(f"Error adding batch {i//batch_size + 1}: {e}")
                continue

        # Persist the changes if supported
        try:
            if hasattr(self.vector_store, 'persist'):
                self.vector_store.persist()
        except Exception:
            pass
        logger.info("Documents successfully added")

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Perform similarity search on the vector store.
        """
        try:
            if filter_dict and hasattr(self.vector_store, 'similarity_search'):
                return self.vector_store.similarity_search(query, k=k, filter=filter_dict)
            elif hasattr(self.vector_store, 'similarity_search'):
                return self.vector_store.similarity_search(query, k=k)
            else:
                # In-memory store exposes a compatible method signature
                return self.vector_store.similarity_search(query, k=k, filter=filter_dict)  # type: ignore
        except Exception as e:
            logger.error(f"Error during similarity search: {e}")
            return []

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[Document, float]]:
        """Perform similarity search with relevance scores."""
        try:
            if filter_dict and hasattr(self.vector_store, 'similarity_search_with_score'):
                return self.vector_store.similarity_search_with_score(query, k=k, filter=filter_dict)
            elif hasattr(self.vector_store, 'similarity_search_with_score'):
                return self.vector_store.similarity_search_with_score(query, k=k)
            else:
                return self.vector_store.similarity_search_with_score(query, k=k, filter=filter_dict)  # type: ignore
        except Exception as e:
            logger.error(f"Error during scored similarity search: {e}")
            return []

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            if self.chroma_client is not None:
                collection = self.chroma_client.get_collection(self.collection_name)
                count = collection.count()
            else:
                # In-memory store
                count = self._mem_count
            stats = {
                "collection_name": self.collection_name,
                "document_count": count,
                "embedding_model": self.embedding_model_name,
                "persist_directory": self.persist_directory if self.chroma_client is not None else "<in-memory>",
            }
            return stats
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}

    def delete_collection(self) -> bool:
        """Delete the entire collection."""
        try:
            if self.chroma_client is not None:
                self.chroma_client.delete_collection(self.collection_name)
                logger.info(f"Deleted collection: {self.collection_name}")
            else:
                # Reset in-memory store
                self.vector_store = _SimpleInMemoryVectorStore(self.embeddings, self.embedding_model_name)
                logger.info("Reset in-memory collection")
            return True
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            return False

    def reset_collection(self) -> bool:
        """Reset the collection (delete and recreate)."""
        try:
            if self.chroma_client is not None:
                try:
                    self.chroma_client.delete_collection(self.collection_name)
                except Exception:
                    pass
                # Reinitialize vector store
                self._initialize_vector_store()
            else:
                self.vector_store = _SimpleInMemoryVectorStore(self.embeddings, self.embedding_model_name)
            logger.info(f"Reset collection: {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False


class _NomicDirectEmbeddings:
    """Direct Nomic embeddings wrapper implementing LangChain Embeddings interface."""

    def __init__(self, model: str, api_key: str):
        self.model = model
        self.api_key = api_key
        # Lazy import nomic
        try:
            from nomic import embed  # noqa: F401
        except Exception as e:
            raise ImportError(f"nomic package not available: {e}")

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        from nomic import embed
        # Ensure API key is available to the nomic client
        if self.api_key and not os.getenv('NOMIC_API_KEY'):
            os.environ['NOMIC_API_KEY'] = self.api_key
        resp = embed.text(texts=texts, model=self.model)
        # Nomic may return a dict with 'embeddings' or a list directly
        vectors = None
        if isinstance(resp, dict):
            vectors = resp.get('embeddings') or resp.get('vectors')
        else:
            vectors = resp
        if vectors is None:
            raise RuntimeError("Nomic embed returned no embeddings")
        return vectors  # type: ignore

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]


class _SimpleInMemoryVectorStore:
    """A minimal in-memory vector store with cosine similarity."""

    def __init__(self, embeddings, embedding_model_name: str):
        self._embeddings = embeddings
        self._embedding_model_name = embedding_model_name
        self._items: List[Tuple[List[float], Document]] = []
        self._count = 0

    def add_documents(self, documents: List[Document]):
        texts = [d.page_content for d in documents]
        vectors = self._embeddings.embed_documents(texts)
        for vec, doc in zip(vectors, documents):
            self._items.append((vec, doc))
        self._count = len(self._items)

    def persist(self):  # no-op for compatibility
        return

    def _filter_docs(self, filter_dict: Optional[Dict[str, Any]]) -> List[Tuple[List[float], Document]]:
        if not filter_dict:
            return self._items
        result = []
        for vec, doc in self._items:
            include = True
            for k, v in filter_dict.items():
                if doc.metadata.get(k) != v:
                    include = False
                    break
            if include:
                result.append((vec, doc))
        return result

    @staticmethod
    def _cosine(a: List[float], b: List[float]) -> float:
        # Avoid importing numpy to keep lightweight
        dot = sum(x*y for x, y in zip(a, b))
        na = sum(x*x for x in a) ** 0.5
        nb = sum(y*y for y in b) ** 0.5
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    def similarity_search(self, query: str, k: int = 5, filter: Optional[Dict[str, Any]] = None) -> List[Document]:  # type: ignore
        candidates = self._filter_docs(filter)
        if not candidates:
            return []
        qv = self._embeddings.embed_query(query)
        scored = [(self._cosine(qv, vec), doc) for vec, doc in candidates]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:k]]

    def similarity_search_with_score(self, query: str, k: int = 5, filter: Optional[Dict[str, Any]] = None) -> List[Tuple[Document, float]]:  # type: ignore
        candidates = self._filter_docs(filter)
        if not candidates:
            return []
        qv = self._embeddings.embed_query(query)
        scored = [(self._cosine(qv, vec), doc) for vec, doc in candidates]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [(doc, score) for score, doc in scored[:k]]


if __name__ == "__main__":
    # Test the vector store manager
    from document_processor import DocumentProcessor

    processor = DocumentProcessor()
    documents = processor.process_all_results()

    if documents:
        vector_manager = VectorStoreManager()
        vector_manager.add_documents(documents)

        test_query = "How to create account"
        results = vector_manager.similarity_search(test_query, k=3)

        print(f"\nTest search for: '{test_query}'")
        for i, doc in enumerate(results, 1):
            print(f"\nResult {i}:")
            print(f"URL: {doc.metadata.get('url', '')}")
            print(f"Content: {doc.page_content[:200]}...")

        stats = vector_manager.get_collection_stats()
        print(f"\nCollection stats: {stats}")
    else:
        print("No documents found to process")
