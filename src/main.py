"""
Main Pipeline
Orchestrates the entire email RAG pipeline:
1. Fetch emails from Gmail
2. Process and chunk emails
3. Generate embeddings
4. Store in vector database
"""

import sys
from pathlib import Path
import yaml
import json
from typing import List, Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from email_fetcher import EmailFetcherApp
from email_processor import EmailProcessor
from embeddings.generator import EmbeddingGenerator
from vector_store import VectorStore


class EmailRAGPipeline:
    """Complete RAG pipeline for emails"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """Initialize the pipeline"""
        print("\n" + "=" * 60)
        print("Email RAG Pipeline - Initialization")
        print("=" * 60)
        
        # Load config
        with open(config_path) as f:
            self.config = yaml.safe_load(f)
        
        # Initialize components
        print("\n1️⃣ Initializing Email Fetcher...")
        self.email_fetcher = EmailFetcherApp()
        
        print("\n2️⃣ Initializing Email Processor...")
        self.processor = EmailProcessor()
        
        print("\n3️⃣ Initializing Embedding Generator...")
        model_name = self.config['embeddings']['model']
        batch_size = self.config['embeddings']['batch_size']
        self.embedding_generator = EmbeddingGenerator(model_name, batch_size)
        
        print("\n4️⃣ Initializing Vector Store...")
        self.vector_store = VectorStore()
        
        print("\n" + "=" * 60)
        print("✅ Pipeline initialized successfully!")
        print("=" * 60)
    
    def run_full_pipeline(self, max_emails: int = None, reset_store: bool = False):
        """
        Run the complete pipeline
        
        Args:
            max_emails: Maximum number of emails to fetch (None = use config)
            reset_store: Whether to reset the vector store before adding new data
        """
        print("\n" + "=" * 60)
        print("Running Full Email RAG Pipeline")
        print("=" * 60)
        
        # Step 1: Fetch emails
        print("\n📧 STEP 1: Fetching emails from Gmail...")
        print("-" * 60)
        
        if not self.email_fetcher.authenticate():
            print("❌ Authentication failed")
            return False
        
        if max_emails is None:
            max_emails = self.config['gmail']['max_results']
        
        emails = self.email_fetcher.fetch_emails(max_emails=max_emails)
        
        if not emails:
            print("⚠️  No emails fetched")
            return False
        
        print(f"✅ Fetched {len(emails)} emails")
        
        # Step 2: Process and chunk emails
        print("\n🔧 STEP 2: Processing and chunking emails...")
        print("-" * 60)
        
        processed_data = self.processor.process_emails(emails)
        
        if not processed_data:
            print("⚠️  No processed data")
            return False
        
        # Extract chunks and metadata
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        # processed_data is a list of chunk dictionaries with metadata already embedded
        for chunk_item in processed_data:
            all_chunks.append(chunk_item['text'])
            
            # Create a copy of the chunk dict without 'text' for metadata
            metadata = {k: v for k, v in chunk_item.items() if k != 'text'}
            all_metadatas.append(metadata)
            
            # Generate chunk_id from email_id and chunk_index
            email_id = chunk_item.get('email_id', 'unknown')
            chunk_index = chunk_item.get('chunk_index', 0)
            chunk_id = f"{email_id}_chunk_{chunk_index}"
            all_ids.append(chunk_id)
        
        print(f"✅ Generated {len(all_chunks)} chunks from {len(processed_data)} emails")
        
        # Step 3: Generate embeddings
        print("\n🔢 STEP 3: Generating embeddings...")
        print("-" * 60)
        
        embeddings = self.embedding_generator.generate_embeddings(all_chunks)
        print(f"✅ Generated {len(embeddings)} embeddings (dimension: {embeddings.shape[1]})")
        
        # Step 4: Store in vector database
        print("\n💾 STEP 4: Storing in vector database...")
        print("-" * 60)
        
        if reset_store:
            self.vector_store.reset()
        
        count = self.vector_store.add_chunks(all_chunks, embeddings, all_metadatas, all_ids)
        print(f"✅ Stored {count} chunks in vector database")
        
        # Show stats
        print("\n📊 FINAL STATISTICS:")
        print("-" * 60)
        stats = self.vector_store.get_stats()
        print(f"  Total chunks in database: {stats['total_chunks']}")
        print(f"  Metadata fields: {', '.join(stats['metadata_fields'][:10])}")
        
        processor_stats = self.processor.get_stats(processed_data)
        print(f"\n  Processing stats:")
        print(f"    - Unique emails: {processor_stats['unique_emails']}")
        print(f"    - Total chunks: {processor_stats['total_chunks']}")
        print(f"    - Avg chunk size: {processor_stats['avg_chunk_size']} chars")
        print(f"    - Chunks per email: {processor_stats['chunks_per_email']}")
        
        print("\n" + "=" * 60)
        print("✅ Pipeline completed successfully!")
        print("=" * 60)
        
        return True
    
    def query_emails(self, query_text: str, n_results: int = 5):
        """
        Query the email database
        
        Args:
            query_text: Text to search for
            n_results: Number of results to return
        """
        print(f"\n🔍 Searching for: '{query_text}'")
        print("-" * 60)
        
        results = self.vector_store.query_by_text(
            query_text,
            self.embedding_generator,
            n_results=n_results
        )
        
        if not results['documents'][0]:
            print("No results found")
            return
        
        print(f"Found {len(results['documents'][0])} results:\n")
        
        for i, (doc, meta, dist) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        )):
            print(f"Result {i+1}:")
            print(f"  Subject: {meta.get('subject', 'N/A')}")
            print(f"  From: {meta.get('sender_name', 'N/A')} <{meta.get('sender_email', 'N/A')}>")
            print(f"  Date: {meta.get('date', 'N/A')}")
            print(f"  Similarity: {1 - dist:.4f}")
            print(f"  Text: {doc[:200]}...")
            print()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Email RAG Pipeline")
    parser.add_argument(
        "--max-emails",
        type=int,
        default=None,
        help="Maximum number of emails to fetch (default: use config)"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset vector store before adding new data"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="Query the database instead of running the pipeline"
    )
    parser.add_argument(
        "--n-results",
        type=int,
        default=5,
        help="Number of search results to return (default: 5)"
    )
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = EmailRAGPipeline()
    
    if args.query:
        # Query mode
        pipeline.query_emails(args.query, args.n_results)
    else:
        # Pipeline mode
        pipeline.run_full_pipeline(args.max_emails, args.reset)


if __name__ == "__main__":
    main()
