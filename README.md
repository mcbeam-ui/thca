# 🤖 Inventory Monitor Bot

Automatically monitors 9 websites for new products and sends Telegram notifications.

## 📋 Monitored Websites

1. **Simply Mary** - https://simplymary.co/collections/all-products
2. **Shop Hello Mary** - https://shophellomary.com/shop/
3. **Crysp** - https://crysp.co/shop-all/ ⚠️ (Has anti-bot protection)
4. **Southern Harvest Hemp** - https://southernharvesthemp.com/collections/all
5. **Kache THCa** - https://kachethca.com/ ⚠️ (Age verification required)
6. **Quantum Exotics** - https://www.quantumexotics.com/category/all-but-no-vips
7. **JGrows420** - https://www.jgrows420.com/s/shop
8. **Blue Ridge Bubble** - https://brbubble.com/shop

## ⚙️ Features

- ✅ Automatic hourly checks via GitHub Actions
- ✅ SQLite database to track products
- ✅ Telegram notifications for new products
- ✅ Handles JavaScript-heavy sites with Playwright
- ✅ Bypasses age verification gates
- ✅ Respectful rate limiting

## 🚀 Setup Instructions

### 1. Create Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` and follow the instructions
3. Save your **bot token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
4. Start a chat with your new bot
5. Get your **chat ID**:
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Look for `"chat":{"id":123456789}` - that's your chat ID

### 2. Setup GitHub Repository

1. Create a new GitHub repository (public or private)
2. Clone this repository locally
3. Add all files to your repository:
   ```bash
   git add .
   git commit -m "Initial commit"
   git push
   ```

### 3. Configure GitHub Secrets

Go to your repository → Settings → Secrets and variables → Actions → New repository secret

Add two secrets:
- **Name:** `TELEGRAM_BOT_TOKEN` | **Value:** Your bot token from step 1
- **Name:** `TELEGRAM_CHAT_ID` | **Value:** Your chat ID from step 1

### 4. Enable GitHub Actions

1. Go to the "Actions" tab in your repository
2. Click "I understand my workflows, go ahead and enable them"
3. The bot will now run automatically every hour!

### 5. Manual Testing (Optional)

Test locally before deploying:

```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Set environment variables
export TELEGRAM_BOT_TOKEN="your_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"

# Run the bot
python inventory_monitor.py
```

## 🔧 Handling Protected Sites

### Age Verification (kachethca.com)
✅ **Automatically handled** - The bot clicks common age verification buttons

### Anti-Bot Protection (crysp.co)
⚠️ **May require additional setup:**

**Option 1: Basic Bypass (Already Implemented)**
The bot uses Playwright with stealth mode, which works for basic protection.

**Option 2: Advanced Bypass (If Option 1 Fails)**
If the site blocks the bot, you'll need a CAPTCHA solving service:

1. **2Captcha** (Recommended - $3 per 1000 CAPTCHAs)
   - Sign up at https://2captcha.com
   - Add to bot:
   ```python
   # In the bot script, add 2captcha integration
   # Cost: ~$0.003 per solve
   ```

2. **Manual CAPTCHA Solving**
   - If CAPTCHAs are rare, you can manually solve them when notified

3. **Skip the Site**
   - Simply remove crysp.co from the WEBSITES list if it's too problematic

**Current Status:** The bot attempts to access crysp.co with stealth mode. If it fails, it will log the error and continue with other sites.

## 📊 Database

The bot maintains an SQLite database (`inventory.db`) that tracks:
- All products ever seen
- When products were first/last seen
- Price changes
- Scan history

## 🔔 Notification Format

When new products are found, you'll receive:

```
🆕 3 New Products on Simply Mary!

• Product Name One - $39.99
• Product Name Two - $49.99
• Product Name Three - $29.99
```

Each product name is clickable and links directly to the product page.

## ⏰ Schedule

The bot runs:
- **Automatically:** Every hour via GitHub Actions
- **Manually:** Click "Run workflow" in the Actions tab
- **Locally:** Run `python inventory_monitor.py` anytime

## 🛠️ Troubleshooting

### Bot doesn't send notifications
- Check that TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set correctly in GitHub Secrets
- Make sure you've started a chat with your bot
- Check the Actions logs for errors

### Site returns 403/blocks the bot
- Some sites (like crysp.co) have anti-bot protection
- Check if Playwright is properly installed: `playwright install chromium`
- Consider using a CAPTCHA solving service (see above)

### Database errors
- The database auto-creates on first run
- Delete `inventory.db` to start fresh
- The database persists between runs via git commits

### Actions workflow fails
- Check the Actions tab for specific error messages
- Ensure all secrets are properly set
- Verify the repository has Actions enabled

## 📝 Customization

### Change check frequency
Edit `.github/workflows/monitor.yml`:
```yaml
schedule:
  - cron: '0 * * * *'  # Every hour
  - cron: '*/30 * * * *'  # Every 30 minutes
  - cron: '0 */2 * * *'  # Every 2 hours
```

### Add/remove websites
Edit the `WEBSITES` list in `inventory_monitor.py`

### Change notification format
Modify the `TelegramNotifier.notify_new_products()` method

## 📄 License

Free to use and modify as needed.

## ⚠️ Important Notes

- Be respectful with scraping frequency
- Some sites may block automated access
- Comply with website Terms of Service
- CAPTCHA solving services cost money (~$3 per 1000 solves)
- The bot is designed to be respectful with 2-second delays between sites
