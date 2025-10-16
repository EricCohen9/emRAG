"""
Embedding Generator
Uses sentence-transformers to generate embeddings from text chunks
"""

from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
from tqdm import tqdm


class EmbeddingGenerator:
    """Generate embeddings using sentence-transformers"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", batch_size: int = 32):
        """
        Initialize the embedding generator
        
        Args:
            model_name: Name of the sentence-transformers model
            batch_size: Batch size for encoding
        """
        self.model_name = model_name
        self.batch_size = batch_size
        
        print(f"📦 Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        print(f"✅ Model loaded! Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as numpy array
        """
        if not text or not text.strip():
            # Return zero vector for empty text
            return np.zeros(self.model.get_sentence_embedding_dimension())
        
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def generate_embeddings(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            show_progress: Whether to show progress bar
            
        Returns:
            Array of embeddings (shape: [num_texts, embedding_dim])
        """
        if not texts:
            return np.array([])
        
        # Filter out empty texts and track their indices
        valid_texts = []
        valid_indices = []
        for i, text in enumerate(texts):
            if text and text.strip():
                valid_texts.append(text)
                valid_indices.append(i)
        
        # Initialize result array
        embedding_dim = self.model.get_sentence_embedding_dimension()
        embeddings = np.zeros((len(texts), embedding_dim))
        
        if not valid_texts:
            return embeddings
        
        # Generate embeddings for valid texts
        if show_progress:
            print(f"🔢 Generating embeddings for {len(valid_texts)} texts...")
        
        valid_embeddings = self.model.encode(
            valid_texts,
            batch_size=self.batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        # Place embeddings at correct indices
        for i, idx in enumerate(valid_indices):
            embeddings[idx] = valid_embeddings[i]
        
        return embeddings
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors"""
        return self.model.get_sentence_embedding_dimension()


if __name__ == "__main__":
    # Test the embedding generator
    print("=" * 60)
    print("Testing Embedding Generator")
    print("=" * 60)
    
    # Initialize generator
    generator = EmbeddingGenerator()
    
    # Test single embedding
    print("\n📝 Testing single text embedding...")
    text = "This is a test email about machine learning and AI."
    embedding = generator.generate_embedding(text)
    print(f"✅ Generated embedding shape: {embedding.shape}")
    print(f"✅ First 5 values: {embedding[:5]}")
    
    # Test batch embeddings
    print("\n📝 Testing batch embeddings...")
    texts = [
        "Meeting scheduled for tomorrow at 3 PM",
        "Please review the attached document",
        "Invoice for last month's services",
        "Happy birthday! Hope you have a great day",
        "Project deadline extended to next week"
    ]
    
    embeddings = generator.generate_embeddings(texts)
    print(f"✅ Generated {len(embeddings)} embeddings")
    print(f"✅ Embeddings shape: {embeddings.shape}")
    
    # Test similarity
    print("\n📊 Testing similarity between texts...")
    from numpy.linalg import norm
    
    # Cosine similarity between first two texts
    sim = np.dot(embeddings[0], embeddings[1]) / (norm(embeddings[0]) * norm(embeddings[1]))
    print(f"✅ Similarity between text 1 and 2: {sim:.4f}")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
