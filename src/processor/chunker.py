"""
Email Chunker Module
Splits email content into chunks for embedding
"""

import re
from typing import List, Dict


class EmailChunker:
    """Chunk email content into smaller pieces"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize chunker
        
        Args:
            config: Configuration with chunk_size, chunk_overlap, etc.
        """
        self.config = config or {}
        self.chunk_size = self.config.get('chunk_size', 500)
        self.chunk_overlap = self.config.get('chunk_overlap', 50)
        self.min_chunk_size = self.config.get('min_chunk_size', 100)
    
    def chunk_text(self, text: str, chunk_size: int = None) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (default from config)
            
        Returns:
            List of text chunks
        """
        if not text or len(text.strip()) == 0:
            return []
        
        chunk_size = chunk_size or self.chunk_size
        
        # If text is shorter than chunk size, return as single chunk
        if len(text) <= chunk_size:
            return [text]
        
        # Try to split by paragraphs first
        chunks = self._chunk_by_paragraphs(text, chunk_size)
        
        # If paragraph-based chunking didn't work well, fall back to character-based
        if not chunks or len(chunks) == 1:
            chunks = self._chunk_by_characters(text, chunk_size)
        
        # Filter out chunks that are too small
        chunks = [c for c in chunks if len(c.strip()) >= self.min_chunk_size]
        
        return chunks
    
    def _chunk_by_paragraphs(self, text: str, chunk_size: int) -> List[str]:
        """
        Chunk text by paragraphs, trying to keep semantic units together
        
        Args:
            text: Text to chunk
            chunk_size: Target chunk size
            
        Returns:
            List of chunks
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
            
            para_size = len(para)
            
            # If single paragraph is larger than chunk_size, split it
            if para_size > chunk_size:
                # Add current chunk if exists
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_size = 0
                
                # Split large paragraph
                sub_chunks = self._chunk_by_sentences(para, chunk_size)
                chunks.extend(sub_chunks)
            
            # If adding this paragraph exceeds chunk_size, start new chunk
            elif current_size + para_size > chunk_size:
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                
                # Start new chunk with overlap from previous
                if chunks and self.chunk_overlap > 0:
                    # Take last paragraph as overlap
                    current_chunk = [current_chunk[-1]] if current_chunk else []
                    current_size = len(current_chunk[0]) if current_chunk else 0
                else:
                    current_chunk = []
                    current_size = 0
                
                current_chunk.append(para)
                current_size += para_size
            
            else:
                current_chunk.append(para)
                current_size += para_size
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    def _chunk_by_sentences(self, text: str, chunk_size: int) -> List[str]:
        """
        Chunk text by sentences
        
        Args:
            text: Text to chunk
            chunk_size: Target chunk size
            
        Returns:
            List of chunks
        """
        # Simple sentence splitting (can be improved)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_size = len(sentence)
            
            if current_size + sentence_size > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                
                # Add overlap
                if self.chunk_overlap > 0 and current_chunk:
                    current_chunk = [current_chunk[-1]]
                    current_size = len(current_chunk[0])
                else:
                    current_chunk = []
                    current_size = 0
            
            current_chunk.append(sentence)
            current_size += sentence_size
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _chunk_by_characters(self, text: str, chunk_size: int) -> List[str]:
        """
        Chunk text by characters with overlap (fallback method)
        
        Args:
            text: Text to chunk
            chunk_size: Chunk size in characters
            
        Returns:
            List of chunks
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            
            # If not at the end, try to break at word boundary
            if end < text_length:
                # Find the last space before the end
                last_space = text.rfind(' ', start, end)
                if last_space != -1 and last_space > start:
                    end = last_space
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap if self.chunk_overlap > 0 else end
        
        return chunks
    
    def chunk_email(self, email: Dict) -> List[Dict]:
        """
        Chunk an email into multiple pieces with metadata
        
        Args:
            email: Email dictionary with 'body_clean' or 'body'
            
        Returns:
            List of chunk dictionaries
        """
        # Use cleaned body if available, otherwise raw body
        body = email.get('body_clean', email.get('body', ''))
        
        if not body:
            return []
        
        # Get text chunks
        text_chunks = self.chunk_text(body)
        
        # Create chunk dictionaries with metadata
        chunks = []
        for i, chunk_text in enumerate(text_chunks):
            chunk = {
                'text': chunk_text,
                'chunk_index': i,
                'total_chunks': len(text_chunks),
                'email_id': email.get('id', ''),
                'thread_id': email.get('thread_id', ''),
                'subject': email.get('subject', ''),
                'from': email.get('from', ''),
                'to': email.get('to', ''),
                'date': email.get('date', ''),
                'labels': email.get('labels', []),
            }
            chunks.append(chunk)
        
        return chunks
    
    def should_chunk(self, text: str) -> bool:
        """
        Determine if text should be chunked
        
        Args:
            text: Text to check
            
        Returns:
            True if text should be chunked
        """
        return len(text) > self.chunk_size
