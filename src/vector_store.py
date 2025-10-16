"""
Vector Store
Manages ChromaDB storage for email embeddings
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import numpy as np
from pathlib import Path
import json
from datetime import datetime


class VectorStore:
    """ChromaDB vector store for email chunks"""
    
    def __init__(self, persist_directory: str = "data/chroma_db", collection_name: str = "email_chunks"):
        """
        Initialize the vector store
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            collection_name: Name of the collection
        """
        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name
        
        # Create directory if it doesn't exist
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Initializing ChromaDB at: {self.persist_directory}")
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Email chunks with embeddings"}
        )
        
        print(f"✅ Collection '{collection_name}' initialized")
        print(f"📊 Current collection size: {self.collection.count()} chunks")
    
    def add_chunks(
        self,
        chunks: List[str],
        embeddings: np.ndarray,
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> int:
        """
        Add chunks with their embeddings and metadata to the store
        
        Args:
            chunks: List of text chunks
            embeddings: Array of embeddings (shape: [num_chunks, embedding_dim])
            metadatas: List of metadata dictionaries for each chunk
            ids: Optional list of IDs (will auto-generate if not provided)
            
        Returns:
            Number of chunks added
        """
        if not chunks:
            print("⚠️  No chunks to add")
            return 0
        
        # Generate IDs if not provided
        if ids is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ids = [f"chunk_{timestamp}_{i}" for i in range(len(chunks))]
        
        # Convert numpy array to list for ChromaDB
        embeddings_list = embeddings.tolist()
        
        # Ensure all metadata values are JSON-serializable
        clean_metadatas = []
        for meta in metadatas:
            clean_meta = {}
            for key, value in meta.items():
                # Convert non-serializable types to strings
                if isinstance(value, (list, dict)):
                    clean_meta[key] = json.dumps(value)
                elif value is None:
                    clean_meta[key] = ""
                else:
                    clean_meta[key] = str(value)
            clean_metadatas.append(clean_meta)
        
        print(f"💾 Adding {len(chunks)} chunks to vector store...")
        
        # Add to collection
        self.collection.add(
            documents=chunks,
            embeddings=embeddings_list,
            metadatas=clean_metadatas,
            ids=ids
        )
        
        print(f"✅ Added {len(chunks)} chunks successfully")
        return len(chunks)
    
    def query(
        self,
        query_embedding: np.ndarray,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query the vector store for similar chunks
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dictionary with ids, documents, metadatas, and distances
        """
        # Convert numpy array to list
        query_embedding_list = query_embedding.tolist()
        
        results = self.collection.query(
            query_embeddings=[query_embedding_list],
            n_results=n_results,
            where=where
        )
        
        return results
    
    def query_by_text(
        self,
        query_text: str,
        embedding_generator,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query using text (will generate embedding automatically)
        
        Args:
            query_text: Query text
            embedding_generator: EmbeddingGenerator instance
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dictionary with ids, documents, metadatas, and distances
        """
        # Generate embedding for query
        query_embedding = embedding_generator.generate_embedding(query_text)
        
        # Query the store
        return self.query(query_embedding, n_results, where)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        count = self.collection.count()
        
        # Sample some metadata to show available fields
        sample_fields = set()
        if count > 0:
            sample = self.collection.get(limit=10)
            if sample['metadatas']:
                for meta in sample['metadatas']:
                    sample_fields.update(meta.keys())
        
        return {
            "total_chunks": count,
            "collection_name": self.collection_name,
            "metadata_fields": sorted(list(sample_fields))
        }
    
    def reset(self):
        """Clear all data from the collection"""
        print(f"⚠️  Resetting collection '{self.collection_name}'...")
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "Email chunks with embeddings"}
        )
        print("✅ Collection reset complete")


if __name__ == "__main__":
    # Test the vector store
    print("=" * 60)
    print("Testing Vector Store")
    print("=" * 60)
    
    # Initialize store
    store = VectorStore(persist_directory="data/test_chroma_db")
    
    # Test adding data
    print("\n📝 Testing add chunks...")
    
    from embeddings.generator import EmbeddingGenerator
    generator = EmbeddingGenerator()
    
    test_chunks = [
        "Meeting scheduled for tomorrow at 3 PM",
        "Please review the attached document",
        "Invoice for last month's services"
    ]
    
    test_embeddings = generator.generate_embeddings(test_chunks, show_progress=False)
    
    test_metadatas = [
        {"email_id": "1", "subject": "Meeting", "from": "john@example.com"},
        {"email_id": "2", "subject": "Review", "from": "jane@example.com"},
        {"email_id": "3", "subject": "Invoice", "from": "billing@example.com"}
    ]
    
    count = store.add_chunks(test_chunks, test_embeddings, test_metadatas)
    print(f"✅ Added {count} chunks")
    
    # Test querying
    print("\n🔍 Testing query...")
    query = "meeting schedule"
    results = store.query_by_text(query, generator, n_results=2)
    
    print(f"✅ Query: '{query}'")
    print(f"✅ Found {len(results['documents'][0])} results:")
    for i, (doc, meta, dist) in enumerate(zip(
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    )):
        print(f"\n  Result {i+1}:")
        print(f"    Text: {doc[:100]}...")
        print(f"    Subject: {meta.get('subject', 'N/A')}")
        print(f"    Distance: {dist:.4f}")
    
    # Test stats
    print("\n📊 Vector Store Stats:")
    stats = store.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Clean up test database
    import shutil
    shutil.rmtree("data/test_chroma_db")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
