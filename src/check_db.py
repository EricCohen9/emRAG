"""Quick script to check ChromaDB stats"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from vector_store import VectorStore

# Initialize vector store
vs = VectorStore()

# Get all data
all_data = vs.collection.get()

# Count unique emails
unique_emails = set()
for metadata in all_data['metadatas']:
    email_id = metadata.get('email_id', 'unknown')
    unique_emails.add(email_id)

# Get stats
stats = vs.get_stats()

print("\n" + "=" * 60)
print("ChromaDB Statistics")
print("=" * 60)
print(f"\n📊 Total chunks in database: {stats['total_chunks']}")
print(f"📧 Unique emails: {len(unique_emails)}")
print(f"📈 Average chunks per email: {stats['total_chunks'] / len(unique_emails):.1f}")
print(f"\n📋 Metadata fields available: {len(stats['metadata_fields'])}")
print(f"   Fields: {', '.join(stats['metadata_fields'][:15])}")

# Show email breakdown
print(f"\n📬 Email IDs in database:")
for i, email_id in enumerate(sorted(unique_emails)[:10], 1):
    # Count chunks for this email
    count = sum(1 for m in all_data['metadatas'] if m.get('email_id') == email_id)
    # Get subject
    subject = next((m.get('subject', 'N/A') for m in all_data['metadatas'] if m.get('email_id') == email_id), 'N/A')
    print(f"   {i}. {email_id[:20]}... ({count} chunks)")
    print(f"      Subject: {subject[:60]}...")

if len(unique_emails) > 10:
    print(f"   ... and {len(unique_emails) - 10} more emails")

print("\n" + "=" * 60)
