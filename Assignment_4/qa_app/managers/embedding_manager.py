"""
Embedding Manager
Handles embedding generation using Ollama's embedding models
"""

import requests
from typing import List, Union


class EmbeddingManager:
    """Manages embedding generation via Ollama"""

    def __init__(
        self,
        model: str = "nomic-embed-text",
        ollama_url: str = "http://localhost:11434"
    ):
        """
        Initialize embedding manager

        Args:
            model: Ollama embedding model name
            ollama_url: Ollama API URL
        """
        self.model = model
        self.ollama_url = ollama_url
        self._embedding_dim = None

    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Text to embed

        Returns:
            List of floats representing the embedding vector
        """
        url = f"{self.ollama_url}/api/embed"

        payload = {
            "model": self.model,
            "input": text
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            
            embeddings = result.get("embeddings", [])
            if embeddings:
                embedding = embeddings[0]
                self._embedding_dim = len(embedding)
                return embedding
            
            embedding = result.get("embedding", [])
            if embedding:
                self._embedding_dim = len(embedding)
                return embedding
                
            print(f"Warning: No embedding returned from Ollama")
            return []
            
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        embeddings = []
        for text in texts:
            embedding = self.get_embedding(text)
            embeddings.append(embedding)
        return embeddings

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings from the current model
        
        Returns:
            Embedding dimension (or 768 as default)
        """
        if self._embedding_dim is not None:
            return self._embedding_dim
            
        test_embedding = self.get_embedding("test")
        if test_embedding:
            return len(test_embedding)
        
        model_dims = {
            "nomic-embed-text": 768,
            "mxbai-embed-large": 1024,
            "all-minilm": 384,
            "snowflake-arctic-embed": 1024,
        }
        
        for model_name, dim in model_dims.items():
            if model_name in self.model.lower():
                return dim
        
        return 768  # Default fallback

    def is_available(self) -> bool:
        """
        Check if the embedding model is available

        Returns:
            True if model is available, False otherwise
        """
        try:
            test_embedding = self.get_embedding("test")
            return len(test_embedding) > 0
        except Exception:
            return False
