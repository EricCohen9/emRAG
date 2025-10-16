# emRAG - Email Retrieval Augmented Generation

A local-first RAG pipeline that indexes your Gmail emails and enables semantic search and AI-powered queries.

## 🚀 Features

- **Gmail Integration**: Fetch emails via Gmail API with OAuth2
- **Local & Free**: Uses sentence-transformers for embeddings and ChromaDB for storage
- **Semantic Search**: Find relevant emails using natural language queries
- **Privacy First**: All data stays on your machine
- **Metadata Filtering**: Search by date, sender, labels
- **Scalable**: Handles thousands of emails efficiently

## 📋 Tech Stack

- **Email Source**: Gmail API
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector DB**: ChromaDB (local, persistent)
- **Framework**: LangChain
- **LLM**: Ollama (local) or OpenAI API (optional)

## 🛠️ Setup

### 1. Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials and save as `config/credentials.json`

### 4. Environment Configuration

```powershell
# Copy example env file
cp .env.example .env

# Edit .env with your settings (optional)
```

## 📁 Project Structure

```
emRAG/
├── src/
│   ├── email_fetcher.py      # Fetch emails from Gmail
│   ├── email_processor.py    # Parse, clean, chunk emails
│   ├── embedder.py            # Generate embeddings
│   ├── vector_store.py        # ChromaDB operations
│   └── rag_query.py           # Query interface
├── data/
│   ├── raw_emails/            # Raw email data (backup)
│   └── chroma_db/             # Vector database
├── config/
│   ├── credentials.json       # Gmail OAuth credentials (you need to add this)
│   └── config.yaml            # App configuration
├── requirements.txt
├── .env                       # Environment variables
└── README.md
```

## 🔄 Workflow

1. **Fetch**: Download emails from Gmail
2. **Process**: Parse, clean, and chunk email content
3. **Embed**: Generate vector embeddings
4. **Store**: Save to ChromaDB with metadata
5. **Query**: Search and retrieve relevant emails

## 📝 Usage

### Step 1: Setup Gmail API (First Time Only)

See [SETUP_GMAIL_API.md](SETUP_GMAIL_API.md) for detailed instructions.

**Quick steps:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download credentials and save as `config/credentials.json`

### Step 2: Test Email Fetching

```powershell
# Activate virtual environment (if not already activated)
.\venv\Scripts\Activate.ps1

# Run the email fetcher (will fetch 5 test emails)
python src/email_fetcher.py
```

On first run, your browser will open for OAuth authentication. This is normal and only happens once.

### Step 3: Fetch All Your Emails

```python
from src.email_fetcher import GmailFetcher

# Initialize and authenticate
fetcher = GmailFetcher()
fetcher.authenticate()

# Fetch emails (adjust max_emails as needed)
emails = fetcher.fetch_emails(max_emails=1000)
```

More features coming soon!

## 🔒 Privacy & Security

- All emails and embeddings stored locally
- OAuth tokens stored securely
- No data sent to third parties (except optional OpenAI API)
- Add `config/credentials.json` and `config/token.json` to `.gitignore`

## 📄 License

MIT