"""
Email Processor Package
Handles cleaning, chunking, and processing of email content
"""

from .cleaner import EmailCleaner
from .chunker import EmailChunker
from .metadata import MetadataExtractor

__all__ = ['EmailCleaner', 'EmailChunker', 'MetadataExtractor']
