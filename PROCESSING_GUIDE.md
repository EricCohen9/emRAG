# Email Processing Guide

## 📚 Overview

The email processor cleans, chunks, and enriches email data for RAG (Retrieval Augmented Generation).

## 🧩 Components

### 1. Email Cleaner (`processor/cleaner.py`)

**Purpose**: Clean raw email content

**Features**:
- ✅ HTML to plain text conversion
- ✅ Email signature removal
- ✅ Quoted text removal (replies/forwards)
- ✅ Whitespace normalization

**Example**:
```python
from processor.cleaner import EmailCleaner

cleaner = EmailCleaner()
cleaned_text = cleaner.clean(html_email, remove_signatures=True)
```

### 2. Email Chunker (`processor/chunker.py`)

**Purpose**: Split emails into smaller, semantic chunks

**Strategy**:
1. **Paragraph-based chunking** (preferred)
   - Keeps semantic units together
   - Splits on double newlines
2. **Sentence-based chunking** (fallback)
   - For dense paragraphs
3. **Character-based chunking** (last resort)
   - Breaks at word boundaries

**Configuration**:
- `chunk_size`: 500 (characters)
- `chunk_overlap`: 50 (for context)
- `min_chunk_size`: 100 (discard small chunks)

**Example**:
```python
from processor.chunker import EmailChunker

chunker = EmailChunker({'chunk_size': 500})
chunks = chunker.chunk_email(email_dict)
# Returns list of chunks with metadata
```

### 3. Metadata Extractor (`processor/metadata.py`)

**Purpose**: Extract and enrich email metadata

**Extracted Fields**:
- **Sender**: name, email, domain
- **Recipient**: email, count
- **Date**: parsed datetime, year, month, day, hour
- **Content Stats**: char/word/line count, URLs
- **Labels**: inbox, sent, important, category

**Example**:
```python
from processor.metadata import MetadataExtractor

extractor = MetadataExtractor()
metadata = extractor.extract_all(email_dict)
```

### 4. Email Processor (`email_processor.py`)

**Purpose**: Main processing pipeline

**Pipeline**:
```
Raw Email → Clean → Extract Metadata → Chunk → Enriched Chunks
```

**Example**:
```python
from email_processor import EmailProcessor

processor = EmailProcessor(config)

# Process single email
chunks = processor.process_email(email)

# Process batch
all_chunks = processor.process_emails(emails)

# Get statistics
stats = processor.get_stats(all_chunks)
```

## 🎯 Usage

### Basic Usage

```python
import json
from email_processor import EmailProcessor
import yaml

# Load config
with open('config/config.yaml') as f:
    config = yaml.safe_load(f)

# Initialize processor
processor = EmailProcessor(config)

# Load raw emails
with open('data/raw_emails/emails_20241016.json') as f:
    emails = json.load(f)

# Process emails
chunks = processor.process_emails(emails)

# Save processed chunks
processor.save_chunks(chunks, 'data/processed_chunks.json')

# View statistics
stats = processor.get_stats(chunks)
print(f"Processed {stats['total_chunks']} chunks from {stats['unique_emails']} emails")
```

### Advanced Usage

```python
from processor import EmailCleaner, EmailChunker, MetadataExtractor

# Custom cleaning
cleaner = EmailCleaner({
    'remove_signatures': True,
    'remove_quoted_text': True
})
cleaned = cleaner.clean(email_body)

# Custom chunking
chunker = EmailChunker({
    'chunk_size': 1000,  # Larger chunks
    'chunk_overlap': 100,
    'min_chunk_size': 200
})
chunks = chunker.chunk_text(cleaned)

# Extract metadata separately
extractor = MetadataExtractor()
metadata = extractor.extract_all(email_dict)
```

## 📊 Output Format

Each processed chunk contains:

```json
{
  "text": "Cleaned email content...",
  "chunk_index": 0,
  "total_chunks": 3,
  "email_id": "18bc123...",
  "thread_id": "18bc456...",
  "subject": "Email subject",
  "sender_name": "John Doe",
  "sender_email": "john@example.com",
  "sender_domain": "example.com",
  "recipient_email": "jane@company.com",
  "recipient_count": 2,
  "date_parsed": "2023-10-16T14:30:00+00:00",
  "year": 2023,
  "month": 10,
  "day": 16,
  "weekday": "Monday",
  "hour": 14,
  "timestamp": 1697466600,
  "category": "personal",
  "is_inbox": true,
  "is_sent": false,
  "is_important": true,
  "char_count": 450,
  "word_count": 75,
  "has_urls": true,
  "url_count": 2,
  "labels": ["INBOX", "IMPORTANT"]
}
```

## ⚙️ Configuration

Edit `config/config.yaml`:

```yaml
processing:
  chunk_size: 500           # Target chunk size
  chunk_overlap: 50         # Overlap for context
  min_chunk_size: 100       # Minimum chunk size
  remove_signatures: true   # Remove signatures
  remove_quoted_text: true  # Remove quotes/replies
```

## 🧪 Testing

Run the test suite:

```bash
python src/test_processor.py
```

Tests include:
- ✅ HTML cleaning
- ✅ Text chunking
- ✅ Metadata extraction
- ✅ Full pipeline processing

## 📈 Statistics

The processor provides statistics:

```python
stats = processor.get_stats(chunks)
# {
#   'total_chunks': 150,
#   'unique_emails': 50,
#   'avg_chunk_size': 450,
#   'chunks_per_email': 3.0,
#   'categories': {'personal': 80, 'work': 70},
#   'top_sender_domains': {'gmail.com': 45, 'company.com': 30}
# }
```

## 🔍 Common Patterns

### Process Fresh Emails

```python
# Fetch emails
from email_fetcher import EmailFetcherApp

app = EmailFetcherApp()
app.authenticate()
emails = app.fetch_emails(max_emails=100)

# Process them
processor = EmailProcessor(config)
chunks = processor.process_emails(emails)
```

### Process Existing File

```python
processor = EmailProcessor(config)
chunks = processor.process_from_file('data/raw_emails/emails_20241016.json')
processor.save_chunks(chunks, 'data/processed.json')
```

### Filter Chunks

```python
# Only important emails
important_chunks = [c for c in chunks if c.get('is_important')]

# Only from specific domain
work_chunks = [c for c in chunks if c.get('sender_domain') == 'company.com']

# Only recent emails
from datetime import datetime
recent_chunks = [c for c in chunks if c.get('year') == 2024]
```

## 🚀 Next Steps

After processing, you can:
1. Generate embeddings (Step 4)
2. Store in vector database (Step 4)
3. Build RAG query interface (Step 5)
