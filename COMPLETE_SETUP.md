# 🚀 COMPLETE SETUP INSTRUCTIONS

## Step-by-Step Guide to Get Your Bot Running

---

## PART 1: CREATE TELEGRAM BOT (5 minutes)

### 1. Create the Bot
1. Open Telegram app
2. Search for **@BotFather**
3. Start a chat with BotFather
4. Send this command: `/newbot`
5. Follow the prompts:
   - Give your bot a name (e.g., "My Inventory Bot")
   - Give your bot a username (must end in 'bot', e.g., "my_inventory_bot")
6. **SAVE THE TOKEN** - It looks like this:
   ```
   123456789:ABCdefGHIjklMNOpqrsTUVwxyz-1234567890
   ```

### 2. Get Your Chat ID
1. Start a chat with your new bot (click the link BotFather gives you)
2. Send any message to your bot (like "hello")
3. Open this URL in your browser (replace YOUR_BOT_TOKEN with the token from step 1):
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
4. Look for this in the response:
   ```json
   "chat":{"id":123456789
   ```
5. **SAVE THAT NUMBER** - That's your chat ID

---

## PART 2: CREATE GITHUB REPOSITORY (3 minutes)

1. Go to https://github.com
2. Click the **+** icon (top right) → **New repository**
3. Repository name: `inventory-monitor` (or anything you want)
4. Choose **Private** (recommended) or Public
5. **DO NOT** check "Add a README" or any other files
6. Click **Create repository**
7. **SAVE THE REPOSITORY URL** - it looks like:
   ```
   https://github.com/YOUR_USERNAME/inventory-monitor.git
   ```

---

## PART 3: UPLOAD FILES TO GITHUB (5 minutes)

### Option A: Using Git Command Line (Recommended)

1. Download ALL the files I provided to a folder on your computer
2. Open Terminal (Mac/Linux) or Command Prompt (Windows)
3. Navigate to that folder:
   ```bash
   cd /path/to/your/downloaded/files
   ```
4. Run these commands (replace YOUR_REPO_URL with your GitHub URL from Part 2):
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin YOUR_REPO_URL
   git push -u origin main
   ```

### Option B: Using GitHub Web Interface

1. Go to your repository on GitHub
2. Click **Add file** → **Upload files**
3. Drag and drop ALL the files I provided
4. Click **Commit changes**
5. **IMPORTANT:** You need to create a folder structure:
   - Create a folder called `.github`
   - Inside that, create `workflows`
   - Inside that, upload the `github_actions_monitor.yml` file and rename it to `monitor.yml`

---

## PART 4: ADD SECRETS TO GITHUB (2 minutes)

1. Go to your repository on GitHub
2. Click **Settings** (top menu)
3. Click **Secrets and variables** → **Actions** (left sidebar)
4. Click **New repository secret**
5. Add first secret:
   - **Name:** `TELEGRAM_BOT_TOKEN`
   - **Secret:** Paste your bot token from Part 1
   - Click **Add secret**
6. Click **New repository secret** again
7. Add second secret:
   - **Name:** `TELEGRAM_CHAT_ID`
   - **Secret:** Paste your chat ID from Part 1
   - Click **Add secret**

---

## PART 5: ENABLE & TEST (2 minutes)

1. Go to the **Actions** tab in your repository
2. If you see a message about workflows, click **I understand my workflows, go ahead and enable them**
3. Click on **Inventory Monitor** workflow (left sidebar)
4. Click **Run workflow** (right side) → **Run workflow** button
5. Wait 2-3 minutes
6. **Check your Telegram!** You should get notifications for all products (since it's the first run)

---

## ✅ YOU'RE DONE!

The bot will now run automatically every hour and notify you of new products.

---

## TROUBLESHOOTING

### "I didn't get any Telegram messages"
- Check the Actions tab for errors
- Make sure you started a chat with your bot
- Verify the secrets are set correctly (Settings → Secrets)
- Run `test_telegram.py` locally to test

### "GitHub Actions shows an error"
- Click on the failed run to see details
- Common issues:
  - Secrets not set
  - File structure incorrect (need .github/workflows/monitor.yml)
  - Python syntax error (unlikely with my code)

### "How do I test locally before deploying?"
```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Set environment variables
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"

# Test Telegram
python test_telegram.py

# Run the bot
python inventory_monitor.py
```

---

## FILE STRUCTURE FOR GITHUB

Your repository should look like this:

```
inventory-monitor/
├── .github/
│   └── workflows/
│       └── monitor.yml
├── .gitignore
├── inventory_monitor.py
├── test_telegram.py
├── requirements.txt
├── README.md
├── START_HERE.md
├── SETUP_GUIDE.md
└── FILE_STRUCTURE.txt
```

The `monitor.yml` file should be inside `.github/workflows/` folder!

---

## FREQUENTLY ASKED QUESTIONS

**Q: How much does this cost?**
A: $0 for GitHub Actions (free tier), $0 for Telegram, $0 for most website scraping. Only crysp.co might need CAPTCHA solving (~$1-3/month if you want it).

**Q: Can I change the frequency?**
A: Yes! Edit the `monitor.yml` file, line 5. Change `'0 * * * *'` to:
- `'*/30 * * * *'` for every 30 minutes
- `'0 */2 * * *'` for every 2 hours

**Q: Can I add more websites?**
A: Yes! Edit `inventory_monitor.py` and add to the WEBSITES list.

**Q: What if a site blocks the bot?**
A: Check the Actions logs. Most are handled automatically. For persistent issues, see SETUP_GUIDE.md.

**Q: Will I get notified for ALL products on first run?**
A: Yes! The database is empty, so everything is "new." Subsequent runs only notify for actual new products.

---

## NEXT STEPS

1. Follow this guide
2. Get bot running
3. Monitor for 2-3 days
4. If any site consistently fails, read SETUP_GUIDE.md for solutions

Good luck! 🚀
