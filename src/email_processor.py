"""
Email Processor - Main Processing Pipeline
Coordinates cleaning, chunking, and metadata extraction
"""

import json
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm

from processor.cleaner import EmailCleaner
from processor.chunker import EmailChunker
from processor.metadata import MetadataExtractor


class EmailProcessor:
    """Main email processing pipeline"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize email processor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Initialize components
        self.cleaner = EmailCleaner(self.config.get('processing', {}))
        self.chunker = EmailChunker(self.config.get('processing', {}))
        self.metadata_extractor = MetadataExtractor()
    
    def process_email(self, email: Dict) -> List[Dict]:
        """
        Process a single email through the pipeline
        
        Args:
            email: Raw email dictionary
            
        Returns:
            List of processed chunks with metadata
        """
        # Step 1: Clean the email
        cleaned_email = self.cleaner.clean_email_dict(email)
        
        # Step 2: Extract metadata
        metadata = self.metadata_extractor.extract_all(cleaned_email)
        
        # Step 3: Chunk the email
        chunks = self.chunker.chunk_email(cleaned_email)
        
        # Step 4: Enrich chunks with metadata
        for chunk in chunks:
            chunk.update(metadata)
        
        # If no chunks (empty email), create single chunk with metadata
        if not chunks:
            chunks = [{
                'text': cleaned_email.get('body_clean', ''),
                'chunk_index': 0,
                'total_chunks': 1,
                **metadata
            }]
        
        return chunks
    
    def process_emails(self, emails: List[Dict], show_progress: bool = True) -> List[Dict]:
        """
        Process multiple emails
        
        Args:
            emails: List of raw email dictionaries
            show_progress: Show progress bar
            
        Returns:
            List of all processed chunks
        """
        all_chunks = []
        
        iterator = tqdm(emails, desc="Processing emails") if show_progress else emails
        
        for email in iterator:
            try:
                chunks = self.process_email(email)
                all_chunks.extend(chunks)
            except Exception as e:
                print(f"⚠️  Error processing email {email.get('id', 'unknown')}: {e}")
                continue
        
        return all_chunks
    
    def process_from_file(self, filepath: Path) -> List[Dict]:
        """
        Process emails from a JSON file
        
        Args:
            filepath: Path to JSON file with emails
            
        Returns:
            List of processed chunks
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            emails = json.load(f)
        
        print(f"📁 Loaded {len(emails)} emails from {filepath}")
        return self.process_emails(emails)
    
    def save_chunks(self, chunks: List[Dict], output_path: Path):
        """
        Save processed chunks to file
        
        Args:
            chunks: List of processed chunks
            output_path: Path to save to
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(chunks)} chunks to {output_path}")
    
    def get_stats(self, chunks: List[Dict]) -> Dict:
        """
        Get statistics about processed chunks
        
        Args:
            chunks: List of processed chunks
            
        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {}
        
        total_chunks = len(chunks)
        unique_emails = len(set(c.get('email_id', '') for c in chunks))
        
        # Calculate average chunk size
        avg_chunk_size = sum(len(c.get('text', '')) for c in chunks) / total_chunks
        
        # Count by category
        categories = {}
        for chunk in chunks:
            cat = chunk.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        # Count by sender domain
        sender_domains = {}
        for chunk in chunks:
            domain = chunk.get('sender_domain', 'unknown')
            sender_domains[domain] = sender_domains.get(domain, 0) + 1
        
        return {
            'total_chunks': total_chunks,
            'unique_emails': unique_emails,
            'avg_chunk_size': int(avg_chunk_size),
            'chunks_per_email': round(total_chunks / unique_emails, 2) if unique_emails > 0 else 0,
            'categories': categories,
            'top_sender_domains': dict(sorted(sender_domains.items(), key=lambda x: x[1], reverse=True)[:10])
        }
