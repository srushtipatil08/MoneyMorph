"""
Embeddings utility for creating and managing vector representations
of knowledge base documents using sentence-transformers.
"""

import os
import pickle
from pathlib import Path
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
import re


class EmbeddingManager:
    """
    Manages text embeddings for the knowledge base using sentence-transformers.
    Provides efficient encoding and caching of embeddings.
    """
    
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """
        Initialize the embedding model.
        
        Args:
            model_name: HuggingFace model name for sentence embeddings
                       'all-MiniLM-L6-v2' is fast, lightweight, and accurate
        """
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
    
    def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding vector for a single text string.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()
    
    def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for multiple texts efficiently.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, convert_to_tensor=False, show_progress_bar=True)
        return [emb.tolist() for emb in embeddings]


class DocumentChunker:
    """
    Handles intelligent chunking of documents for better retrieval.
    """
    
    @staticmethod
    def chunk_by_paragraphs(text: str, max_chunk_size: int = 500) -> List[str]:
        """
        Split text into chunks based on paragraphs, respecting max size.
        
        Args:
            text: Input text to chunk
            max_chunk_size: Maximum words per chunk
            
        Returns:
            List of text chunks
        """
        # Split by double newlines (paragraphs)
        paragraphs = re.split(r'\n\s*\n', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            para_words = len(para.split())
            
            if current_size + para_words <= max_chunk_size:
                current_chunk.append(para)
                current_size += para_words
            else:
                # Save current chunk
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                
                # Start new chunk
                current_chunk = [para]
                current_size = para_words
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    @staticmethod
    def chunk_by_sections(text: str) -> List[Tuple[str, str]]:
        """
        Split text by markdown headers (##) for better context preservation.
        
        Args:
            text: Input markdown text
            
        Returns:
            List of (header, content) tuples
        """
        # Split by ## headers
        sections = re.split(r'\n##\s+', text)
        
        chunks = []
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Extract header (first line)
            lines = section.split('\n', 1)
            header = lines[0].strip()
            content = lines[1].strip() if len(lines) > 1 else ''
            
            if content:
                chunks.append((header, content))
        
        return chunks


def load_knowledge_base(knowledge_dir: Path) -> List[Tuple[str, str, str]]:
    """
    Load all knowledge base documents from directory.
    
    Args:
        knowledge_dir: Path to knowledge base directory
        
    Returns:
        List of (filename, chunk_id, text) tuples
    """
    documents = []
    chunker = DocumentChunker()
    
    for txt_file in knowledge_dir.glob('*.txt'):
        with open(txt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Chunk by paragraphs
        chunks = chunker.chunk_by_paragraphs(content, max_chunk_size=400)
        
        for idx, chunk in enumerate(chunks):
            doc_id = f"{txt_file.stem}_chunk_{idx}"
            documents.append((txt_file.stem, doc_id, chunk))
    
    return documents


def create_vector_store(knowledge_dir: Path, cache_dir: Path):
    """
    Create and cache embeddings for all knowledge base documents.
    
    Args:
        knowledge_dir: Path to knowledge base text files
        cache_dir: Path to save cached embeddings
    """
    print("Loading knowledge base documents...")
    documents = load_knowledge_base(knowledge_dir)
    print(f"Loaded {len(documents)} document chunks")
    
    print("Creating embeddings...")
    embedding_manager = EmbeddingManager()
    
    texts = [doc[2] for doc in documents]
    metadata = [(doc[0], doc[1]) for doc in documents]
    
    embeddings = embedding_manager.create_embeddings_batch(texts)
    print(f"Created {len(embeddings)} embeddings")
    
    # Save to cache
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / 'embeddings_cache.pkl'
    
    cache_data = {
        'texts': texts,
        'embeddings': embeddings,
        'metadata': metadata,
        'model_name': embedding_manager.model_name
    }
    
    with open(cache_file, 'wb') as f:
        pickle.dump(cache_data, f)
    
    print(f"Embeddings cached to {cache_file}")
    return cache_data


def load_cached_embeddings(cache_dir: Path):
    """
    Load previously cached embeddings.
    
    Args:
        cache_dir: Path to cached embeddings
        
    Returns:
        Dictionary with texts, embeddings, and metadata
    """
    cache_file = cache_dir / 'embeddings_cache.pkl'
    
    if not cache_file.exists():
        return None
    
    with open(cache_file, 'rb') as f:
        cache_data = pickle.load(f)
    
    return cache_data
