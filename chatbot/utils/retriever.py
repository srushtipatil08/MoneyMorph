"""
Vector retrieval using FAISS for efficient similarity search.
"""

import faiss
import numpy as np
from typing import List, Tuple
from pathlib import Path
from .embeddings import EmbeddingManager, load_cached_embeddings, create_vector_store


class FAISSRetriever:
    """
    Manages FAISS vector store for efficient similarity search.
    """
    
    def __init__(self, cache_dir: Path):
        """
        Initialize FAISS retriever with cached embeddings.
        
        Args:
            cache_dir: Path to directory containing cached embeddings
        """
        self.cache_dir = cache_dir
        self.embedding_manager = EmbeddingManager()
        self.index = None
        self.texts = []
        self.metadata = []
        
        # Load or create vector store
        self._initialize_vector_store()
    
    def _initialize_vector_store(self):
        """Load cached embeddings or create new ones if they don't exist."""
        cache_data = load_cached_embeddings(self.cache_dir)
        
        if cache_data is None:
            # Create new embeddings
            knowledge_dir = self.cache_dir.parent / 'knowledge_base'
            print(f"No cache found. Creating embeddings from {knowledge_dir}")
            cache_data = create_vector_store(knowledge_dir, self.cache_dir)
        
        # Load data
        self.texts = cache_data['texts']
        self.metadata = cache_data['metadata']
        embeddings = np.array(cache_data['embeddings'], dtype='float32')
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)  # L2 distance (Euclidean)
        self.index.add(embeddings)
        
        print(f"FAISS index initialized with {len(self.texts)} documents")
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
        """
        Retrieve most relevant documents for a query.
        
        Args:
            query: User's question
            top_k: Number of top results to return
            
        Returns:
            List of (text, score, source) tuples, ordered by relevance
        """
        # Create query embedding
        query_embedding = np.array([self.embedding_manager.create_embedding(query)], dtype='float32')
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Prepare results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.texts):  # Valid index
                text = self.texts[idx]
                source = self.metadata[idx][0]  # Filename
                # Convert L2 distance to similarity score (lower distance = higher similarity)
                similarity = 1 / (1 + distance)
                results.append((text, similarity, source))
        
        return results
    
    def retrieve_with_threshold(self, query: str, top_k: int = 3, threshold: float = 0.3) -> List[Tuple[str, float, str]]:
        """
        Retrieve documents above a similarity threshold.
        
        Args:
            query: User's question
            top_k: Maximum number of results
            threshold: Minimum similarity score (0-1)
            
        Returns:
            List of (text, score, source) tuples above threshold
        """
        results = self.retrieve(query, top_k=top_k)
        filtered = [(text, score, source) for text, score, source in results if score >= threshold]
        return filtered if filtered else results[:1]  # Return at least one result
    
    def rebuild_index(self):
        """Rebuild the vector store from scratch."""
        knowledge_dir = self.cache_dir.parent / 'knowledge_base'
        print(f"Rebuilding index from {knowledge_dir}")
        cache_data = create_vector_store(knowledge_dir, self.cache_dir)
        self._initialize_vector_store()
        print("Index rebuilt successfully")
