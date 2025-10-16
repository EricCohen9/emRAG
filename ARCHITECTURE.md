# Code Architecture

## 📁 Project Structure

```
src/
├── __init__.py                  # Main package init
├── email_fetcher.py             # Main entry point / CLI
├── gmail/                       # Gmail-specific functionality
│   ├── __init__.py              # Gmail package exports
│   ├── auth.py                  # OAuth authentication
│   ├── fetcher.py               # Email fetching logic
│   └── parser.py                # Email parsing utilities
├── processor/                   # Email processing ✅ DONE
│   ├── __init__.py              # Processor package exports
│   ├── cleaner.py               # HTML removal, signature detection
│   ├── chunker.py               # Text chunking strategies
│   └── metadata.py              # Metadata extraction
├── email_processor.py           # Main processing pipeline ✅ DONE
├── test_processor.py            # Processor tests ✅ DONE
├── (future) embeddings/         # Embedding generation
└── (future) rag/                # RAG query interface
```

## 🧩 Module Responsibilities

### `src/email_fetcher.py`
**Main Application Entry Point**
- `EmailFetcherApp`: High-level app class
- `main()`: CLI entry point for testing
- Coordinates between auth and fetching
- Minimal business logic

### `src/gmail/auth.py`
**Authentication Module**
- `GmailAuthenticator`: Handles all OAuth2 flows
- Manages credential storage (`token.pickle`)
- Supports both browser and manual auth
- Credential refresh logic
- Service builder

**Key Methods:**
- `authenticate(use_manual=False)`: Main auth flow
- `get_service()`: Returns Gmail API service
- `_browser_auth()`: Browser-based OAuth
- `_manual_auth()`: Manual code entry OAuth

### `src/gmail/fetcher.py`
**Email Fetching Module**
- `GmailFetcher`: Fetches emails from Gmail API
- Handles pagination
- Manages batch fetching
- Saves raw email data

**Key Methods:**
- `get_message_ids()`: Get list of message IDs
- `get_message_details()`: Fetch single email
- `fetch_emails()`: Batch fetch with progress
- `_save_raw_emails()`: Persist to disk

### `src/gmail/parser.py`
**Email Parsing Module**
- `EmailParser`: Parse Gmail API responses
- Extracts headers (from, to, subject, date)
- Decodes email bodies (plain text & HTML)
- Handles multipart messages

**Key Methods:**
- `parse_message()`: Main parsing entry point
- `_extract_body()`: Recursive body extraction
- `_decode_body()`: Base64 decoding

### `src/processor/cleaner.py` ✅
**Email Cleaning Module**
- `EmailCleaner`: Cleans email content
- Converts HTML to plain text
- Removes email signatures
- Removes quoted/replied text
- Normalizes whitespace

**Key Methods:**
- `clean()`: Main cleaning entry point
- `_html_to_text()`: HTML conversion
- `_remove_signatures()`: Signature detection
- `_remove_quotes()`: Quote removal

### `src/processor/chunker.py` ✅
**Text Chunking Module**
- `EmailChunker`: Splits emails into chunks
- Smart paragraph-based chunking
- Sentence-based fallback
- Configurable overlap for context

**Key Methods:**
- `chunk_text()`: Main chunking entry point
- `chunk_email()`: Chunk with metadata
- `_chunk_by_paragraphs()`: Paragraph chunking
- `_chunk_by_sentences()`: Sentence chunking

### `src/processor/metadata.py` ✅
**Metadata Extraction Module**
- `MetadataExtractor`: Extracts email metadata
- Parses sender/recipient info
- Extracts dates and timestamps
- Content statistics (word count, URLs)
- Gmail label categorization

**Key Methods:**
- `extract_all()`: Extract all metadata
- `extract_sender_info()`: Parse sender
- `extract_date_info()`: Parse dates
- `extract_content_stats()`: Content analysis

### `src/email_processor.py` ✅
**Main Processing Pipeline**
- `EmailProcessor`: Coordinates processing
- Combines cleaner, chunker, metadata
- Batch processing with progress
- Save/load functionality

**Key Methods:**
- `process_email()`: Process single email
- `process_emails()`: Batch processing
- `get_stats()`: Processing statistics

## 🔄 Data Flow

```
1. User runs email_fetcher.py
2. EmailFetcherApp initializes
3. GmailAuthenticator handles OAuth
4. Gmail API service is created
5. GmailFetcher receives service
6. GmailFetcher.fetch_emails():
   a. Gets message IDs (paginated)
   b. Fetches each message
   c. EmailParser parses each message
   d. Returns structured email list
   e. Saves to data/raw_emails/
```

## ✅ Benefits of This Structure

1. **Separation of Concerns**
   - Auth logic separate from fetching
   - Parsing decoupled from API calls

2. **Testability**
   - Each module can be tested independently
   - Easy to mock Gmail API responses

3. **Maintainability**
   - Clear responsibility boundaries
   - Easy to find and fix bugs
   - Simple to add features

4. **Reusability**
   - Import `GmailAuthenticator` anywhere
   - Use `EmailParser` independently
   - `GmailFetcher` works with any service

5. **Extensibility**
   - Easy to add new authentication methods
   - Simple to add new email sources
   - Parser can be enhanced without touching fetcher

## 🔮 Future Extensions

```
src/
├── processor/                   ✅ DONE
│   ├── __init__.py
│   ├── cleaner.py              # HTML removal, signature detection
│   ├── chunker.py              # Text chunking strategies
│   └── metadata.py             # Metadata extraction
├── embeddings/
│   ├── __init__.py
│   ├── generator.py            # Embedding generation
│   └── models.py               # Model management
└── rag/
    ├── __init__.py
    ├── vector_store.py         # ChromaDB interface
    ├── retriever.py            # Semantic search
    └── query.py                # Query interface
```

## 📝 Usage Examples

### Basic Usage
```python
from src.email_fetcher import EmailFetcherApp

app = EmailFetcherApp()
app.authenticate()
emails = app.fetch_emails(max_emails=100)
```

### Using Individual Modules
```python
from src.gmail import GmailAuthenticator, GmailFetcher
from pathlib import Path
import yaml

# Load config
with open('config/config.yaml') as f:
    config = yaml.safe_load(f)

# Authenticate
auth = GmailAuthenticator(
    credentials_path=Path('config/credentials.json'),
    token_path=Path('config/token.pickle'),
    scopes=config['gmail']['scopes']
)
auth.authenticate()
service = auth.get_service()

# Fetch emails
fetcher = GmailFetcher(service, config)
emails = fetcher.fetch_emails(max_emails=50)
```

### Custom Parsing
```python
from src.gmail.parser import EmailParser

# Parse a single Gmail API message
parsed = EmailParser.parse_message(raw_message)
print(parsed['subject'])
print(parsed['body'])
```

## 🧪 Testing Strategy

Each module can be tested independently:

```python
# Test auth
def test_auth():
    auth = GmailAuthenticator(...)
    assert auth.authenticate() == True

# Test parser
def test_parser():
    mock_message = {...}  # Mock Gmail API response
    result = EmailParser.parse_message(mock_message)
    assert result['subject'] == 'Expected Subject'

# Test fetcher
def test_fetcher():
    mock_service = MockGmailService()
    fetcher = GmailFetcher(mock_service, config)
    emails = fetcher.fetch_emails(max_emails=5)
    assert len(emails) == 5
```
