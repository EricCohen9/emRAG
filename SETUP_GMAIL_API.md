# Gmail API Setup Guide

Follow these steps to set up Gmail API access for the emRAG project.

## 🔐 Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** at the top
3. Click **"New Project"**
4. Name it: `emRAG` (or any name you prefer)
5. Click **"Create"**

## 📡 Step 2: Enable Gmail API

1. In the Cloud Console, make sure your new project is selected
2. Go to **"APIs & Services"** → **"Library"** (or search for "Gmail API")
3. Search for **"Gmail API"**
4. Click on it
5. Click **"Enable"**

## 🔑 Step 3: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"+ CREATE CREDENTIALS"** at the top
3. Select **"OAuth client ID"**

### Configure OAuth Consent Screen (if prompted):
- Select **"External"** (unless you have Google Workspace)
- Click **"Create"**
- Fill in required fields:
  - **App name**: `emRAG`
  - **User support email**: Your email
  - **Developer contact email**: Your email
- Click **"Save and Continue"**
- Click **"Add or Remove Scopes"**
  - Search for: `gmail.readonly`
  - Check the box for `https://www.googleapis.com/auth/gmail.readonly`
  - Click **"Update"**
- Click **"Save and Continue"**
- Add your email as a test user
- Click **"Save and Continue"**

### Create OAuth Client ID:
1. Back in **"Credentials"**, click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
2. **Application type**: Select **"Desktop app"**
3. **Name**: `emRAG Desktop Client`
4. Click **"Create"**
5. A popup will show your Client ID and Client Secret
6. Click **"DOWNLOAD JSON"**

## 💾 Step 4: Save Credentials

1. The downloaded file will be named something like `client_secret_xxxxx.json`
2. Rename it to: **`credentials.json`**
3. Move it to your emRAG project folder:
   ```
   emRAG/config/credentials.json
   ```

## ✅ Step 5: Test Authentication

1. Make sure your virtual environment is activated:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. Run the email fetcher test:
   ```powershell
   python src/email_fetcher.py
   ```

3. Your browser will open automatically
4. Sign in with your Google account
5. Click **"Continue"** when it says "Google hasn't verified this app"
6. Click **"Continue"** again
7. Select all permissions (read Gmail)
8. Click **"Continue"**

## 🎉 Done!

Your Gmail API is now set up! A `token.pickle` file will be created in `config/` to save your credentials for future runs.

## 🔒 Security Notes

- **Never commit** `credentials.json` or `token.pickle` to git
- These files are already in `.gitignore`
- The app only has **read-only** access to your Gmail
- You can revoke access anytime at: https://myaccount.google.com/permissions

## ❓ Troubleshooting

### "Credentials file not found"
- Make sure `credentials.json` is in the `config/` folder
- Check the filename is exactly `credentials.json` (not `.json.json`)

### "Access blocked: This app's request is invalid"
- Make sure you added your email as a test user in OAuth consent screen
- Try creating the OAuth client ID again

### "Invalid grant" or "Token expired"
- Delete `config/token.pickle`
- Run the authentication again

### "Gmail API has not been used in project"
- Make sure you enabled Gmail API (Step 2)
- Wait a few minutes and try again
