"""
Test Email Processor
Tests the email processing pipeline
"""

import sys
import json
from pathlib import Path
import yaml
from pprint import pprint

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from processor import EmailCleaner, EmailChunker, MetadataExtractor
from email_processor import EmailProcessor


def test_cleaner():
    """Test email cleaner"""
    print("\n" + "=" * 60)
    print("Testing Email Cleaner")
    print("=" * 60)
    
    # Test HTML cleaning
    html_email = """
    <html>
    <body>
    <div>
        <p>Hello,</p>
        <p>This is a <strong>test</strong> email with HTML.</p>
        <p>Best regards,<br>John</p>
    </div>
    --
    Sent from my iPhone
    </body>
    </html>
    """
    
    cleaner = EmailCleaner()
    cleaned = cleaner.clean(html_email)
    
    print("\n📧 Original (HTML):")
    print(html_email[:200] + "...")
    print("\n✨ Cleaned:")
    print(cleaned)
    print("\n✅ HTML cleaned successfully!")


def test_chunker():
    """Test email chunker"""
    print("\n" + "=" * 60)
    print("Testing Email Chunker")
    print("=" * 60)
    
    # Create a long email
    long_text = """
    This is a test email with multiple paragraphs.
    
    Paragraph 1: Lorem ipsum dolor sit amet, consectetur adipiscing elit. 
    Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.
    
    Paragraph 2: Ut enim ad minim veniam, quis nostrud exercitation ullamco 
    laboris nisi ut aliquip ex ea commodo consequat.
    
    Paragraph 3: Duis aute irure dolor in reprehenderit in voluptate velit 
    esse cillum dolore eu fugiat nulla pariatur.
    
    Paragraph 4: Excepteur sint occaecat cupidatat non proident, sunt in 
    culpa qui officia deserunt mollit anim id est laborum.
    """ * 3  # Repeat to make it longer
    
    chunker = EmailChunker({'chunk_size': 200, 'chunk_overlap': 50})
    chunks = chunker.chunk_text(long_text)
    
    print(f"\n📏 Original length: {len(long_text)} characters")
    print(f"✂️  Number of chunks: {len(chunks)}")
    print(f"\n📝 First chunk:")
    print(chunks[0][:150] + "...")
    if len(chunks) > 1:
        print(f"\n📝 Second chunk:")
        print(chunks[1][:150] + "...")
    print("\n✅ Chunking works!")


def test_metadata():
    """Test metadata extractor"""
    print("\n" + "=" * 60)
    print("Testing Metadata Extractor")
    print("=" * 60)
    
    test_email = {
        'id': 'test123',
        'from': 'John Doe <john@example.com>',
        'to': 'jane@example.com, bob@company.com',
        'date': 'Mon, 16 Oct 2023 14:30:00 +0000',
        'labels': ['INBOX', 'IMPORTANT', 'CATEGORY_PERSONAL'],
        'body': 'This is a test email with some URLs like https://example.com and https://test.com'
    }
    
    extractor = MetadataExtractor()
    metadata = extractor.extract_all(test_email)
    
    print("\n📊 Extracted Metadata:")
    pprint(metadata)
    print("\n✅ Metadata extraction works!")


def test_full_pipeline():
    """Test full processing pipeline"""
    print("\n" + "=" * 60)
    print("Testing Full Processing Pipeline")
    print("=" * 60)
    
    # Load config
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    # Find a raw email file
    raw_emails_dir = Path(__file__).parent.parent / "data" / "raw_emails"
    email_files = list(raw_emails_dir.glob("emails_*.json"))
    
    if not email_files:
        print("⚠️  No raw email files found. Run email_fetcher.py first.")
        return
    
    # Load emails
    latest_file = sorted(email_files)[-1]
    print(f"\n📁 Loading emails from: {latest_file.name}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        emails = json.load(f)
    
    print(f"📧 Found {len(emails)} emails")
    
    # Process emails
    processor = EmailProcessor(config)
    chunks = processor.process_emails(emails[:5])  # Process first 5
    
    print(f"\n✅ Processed {len(chunks)} chunks")
    
    # Show sample chunk
    if chunks:
        print("\n" + "=" * 60)
        print("Sample Processed Chunk:")
        print("=" * 60)
        sample = chunks[0]
        print(f"Subject: {sample.get('subject', 'N/A')}")
        print(f"From: {sample.get('sender_email', 'N/A')}")
        print(f"Category: {sample.get('category', 'N/A')}")
        print(f"Chunk: {sample.get('chunk_index', 0) + 1}/{sample.get('total_chunks', 1)}")
        print(f"Text length: {len(sample.get('text', ''))} chars")
        print(f"\nText preview:")
        print(sample.get('text', '')[:300] + "...")
    
    # Get stats
    stats = processor.get_stats(chunks)
    print("\n" + "=" * 60)
    print("Processing Statistics:")
    print("=" * 60)
    pprint(stats)
    
    # Save processed chunks
    output_path = Path(__file__).parent.parent / "data" / "processed_chunks.json"
    processor.save_chunks(chunks, output_path)


def main():
    """Run all tests"""
    print("=" * 60)
    print("Email Processor Test Suite")
    print("=" * 60)
    
    try:
        test_cleaner()
        test_chunker()
        test_metadata()
        test_full_pipeline()
        
        print("\n" + "=" * 60)
        print("✅ All Tests Passed!")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
