"""
Debug Gmail Fetcher
Fetch more emails and show statistics
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from email_fetcher import EmailFetcherApp
import yaml
from collections import Counter

# Load config
config_path = Path(__file__).parent.parent / "config" / "config.yaml"
with open(config_path) as f:
    config = yaml.safe_load(f)

print("=" * 60)
print("Gmail Debug - Fetch More Emails")
print("=" * 60)

# Initialize app
app = EmailFetcherApp()

# Authenticate
if not app.authenticate():
    print("❌ Authentication failed")
    sys.exit(1)

print("\n📧 Fetching 20 emails to analyze...")

# Fetch more emails
emails = app.fetch_emails(max_emails=20, save_raw=False)

if not emails:
    print("⚠️  No emails found")
    sys.exit(1)

print(f"\n✅ Fetched {len(emails)} emails")

# Analyze
print("\n" + "=" * 60)
print("Analysis:")
print("=" * 60)

# Count senders
senders = Counter()
for email in emails:
    sender = email.get('from', 'Unknown')
    senders[sender] += 1

print("\n👤 Top Senders:")
for sender, count in senders.most_common(5):
    print(f"  {sender}: {count} emails")

# Count empty vs non-empty
empty_count = sum(1 for e in emails if len(e.get('body', '').strip()) < 5)
non_empty_count = len(emails) - empty_count

print(f"\n📊 Content:")
print(f"  Empty bodies: {empty_count}")
print(f"  With content: {non_empty_count}")

# Show samples
print("\n" + "=" * 60)
print("Sample Emails:")
print("=" * 60)

for i, email in enumerate(emails[:5], 1):
    print(f"\n{i}. Subject: {email.get('subject', '(no subject)')}")
    print(f"   From: {email.get('from', 'Unknown')}")
    print(f"   To: {email.get('to', 'Unknown')}")
    print(f"   Labels: {', '.join(email.get('labels', []))}")
    body = email.get('body', '').strip()
    if body:
        print(f"   Body length: {len(body)} chars")
        print(f"   Preview: {body[:100]}...")
    else:
        print(f"   Body: (empty)")

# Check labels
print("\n" + "=" * 60)
print("Email Types:")
print("=" * 60)

sent_count = sum(1 for e in emails if 'SENT' in e.get('labels', []))
inbox_count = sum(1 for e in emails if 'INBOX' in e.get('labels', []))
both_count = sum(1 for e in emails if 'SENT' in e.get('labels', []) and 'INBOX' in e.get('labels', []))

print(f"SENT emails: {sent_count}")
print(f"INBOX emails: {inbox_count}")
print(f"Both (sent to yourself): {both_count}")

print("\n💡 Interpretation:")
if both_count == len(emails):
    print("⚠️  All emails are sent to yourself (SENT + INBOX)")
    print("This is normal if you:")
    print("  - Send yourself reminders")
    print("  - Save drafts by emailing yourself")
    print("  - This is a test Gmail account")
    print("\nTo fetch real emails:")
    print("  1. Remove 'SENT' from labels in config.yaml")
    print("  2. Or specify only 'INBOX' label")
elif empty_count > len(emails) * 0.7:
    print("⚠️  Most emails are empty")
    print("This could mean:")
    print("  - These are placeholder/draft emails")
    print("  - Email body extraction isn't working")
    print("  - Your Gmail has mostly empty emails")
else:
    print("✅ You have a mix of real emails!")
