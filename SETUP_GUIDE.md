# 🚀 Quick Setup Guide

## Overview: Bypassing Age Gates & CAPTCHAs

### Age Verification (kachethca.com)
**Status:** ✅ **Automatically Handled**

The bot uses Playwright to:
1. Load the page
2. Detect age verification buttons (looks for text like "Yes", "I am 21+", "Enter")
3. Click the button automatically
4. Wait for the main content to load
5. Scrape products

**Cost:** FREE - No additional setup needed

**Success Rate:** ~95% (most age gates use standard HTML buttons)

---

### Anti-Bot Protection & CAPTCHAs (crysp.co)

**Status:** ⚠️ **May Need Manual Intervention**

#### Current Setup (FREE)
The bot attempts to bypass using:
- Playwright with stealth mode
- Realistic browser fingerprinting
- Human-like delays

**This works for basic protection, but may fail for advanced anti-bot systems.**

#### If Basic Bypass Fails

You have 3 options:

#### **Option 1: 2Captcha Service** (Recommended if site is important)

**Cost:** ~$3 per 1,000 CAPTCHAs solved
**Setup time:** 10 minutes

1. Sign up at https://2captcha.com
2. Add funds ($3 minimum)
3. Get your API key
4. Add to GitHub Secrets:
   - Name: `CAPTCHA_API_KEY`
   - Value: Your 2captcha API key

5. Update bot code (add this to inventory_monitor.py):

```python
import os
from twocaptcha import TwoCaptcha

def solve_captcha(page):
    """Solve CAPTCHA using 2Captcha"""
    api_key = os.getenv('CAPTCHA_API_KEY')
    if not api_key:
        return False
    
    solver = TwoCaptcha(api_key)
    
    try:
        # Get site key from page
        site_key = page.evaluate('document.querySelector("[data-sitekey]").getAttribute("data-sitekey")')
        
        # Solve captcha
        result = solver.recaptcha(
            sitekey=site_key,
            url=page.url
        )
        
        # Submit solution
        page.evaluate(f'document.getElementById("g-recaptcha-response").innerHTML="{result["code"]}"')
        page.click('button[type="submit"]')
        
        return True
    except Exception as e:
        print(f"CAPTCHA solve failed: {e}")
        return False
```

**Pros:**
- Automatic solving
- High success rate (>95%)
- Very cheap (~$0.003 per solve)

**Cons:**
- Costs money
- Takes 10-30 seconds per solve

---

#### **Option 2: Manual CAPTCHA Solving** (If site rarely changes)

If the site only shows CAPTCHAs occasionally:

1. Get notified when CAPTCHA appears
2. Manually visit the site in your browser
3. Solve CAPTCHA once
4. Copy cookies
5. Bot reuses cookies for future requests

**Setup:**
```python
# Add to bot code
def save_cookies(page, website_name):
    cookies = page.context.cookies()
    with open(f'{website_name}_cookies.json', 'w') as f:
        json.dump(cookies, f)

def load_cookies(context, website_name):
    try:
        with open(f'{website_name}_cookies.json', 'r') as f:
            cookies = json.load(f)
            context.add_cookies(cookies)
    except FileNotFoundError:
        pass
```

**Pros:**
- Free
- You control when to solve

**Cons:**
- Manual intervention required
- Cookies expire (need to redo)

---

#### **Option 3: Skip the Site** (Easiest)

If crysp.co is not critical:

1. Open `inventory_monitor.py`
2. Find the WEBSITES list
3. Comment out or remove the crysp.co entry:

```python
WEBSITES = [
    # ... other sites ...
    # {
    #     'name': 'Crysp',
    #     'url': 'https://crysp.co/shop-all/',
    #     ...
    # },
]
```

**Pros:**
- No setup needed
- No costs
- No maintenance

**Cons:**
- Miss products from that site

---

## Recommended Approach

### For Most Users:
1. Start with the **FREE built-in bypass** (already configured)
2. Monitor the Actions logs for a few days
3. If crysp.co consistently fails → Choose Option 1 (2Captcha) or Option 3 (Skip)

### If Budget = $0:
Use Option 3 (Skip the site)

### If Budget = $3-5/month:
Use Option 1 (2Captcha) - You'll probably spend < $1/month since:
- Bot only runs when products actually change
- Most sites don't show CAPTCHAs every time
- Hourly checks = max 720 CAPTCHAs/month = $2.16/month (unlikely to hit this)

---

## Testing the Bot Locally

Before deploying to GitHub Actions, test locally:

```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Set environment variables (Linux/Mac)
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"

# Or on Windows
set TELEGRAM_BOT_TOKEN=your_token
set TELEGRAM_CHAT_ID=your_chat_id

# Run the bot
python inventory_monitor.py
```

Watch the output:
- ✅ = Site scraped successfully
- ❌ = Site failed (check error message)
- 🆕 = New products found

---

## What to Expect

### First Run:
- **All products will be "new"** - the database is empty
- You'll get notifications for every existing product
- This is normal!

### Subsequent Runs:
- Only actually new products trigger notifications
- The database remembers what it's seen

### If a Site Fails:
- Check the Actions logs (GitHub) or console output (local)
- Error messages will tell you what went wrong
- Other sites will continue working

---

## Cost Summary

| Component | Cost |
|-----------|------|
| GitHub Actions | **FREE** (2,000 minutes/month) |
| Telegram Bot | **FREE** |
| Basic Scraping | **FREE** |
| Age Gate Bypass | **FREE** |
| 2Captcha (optional) | **$3/1000 solves** (~$1/month) |

**Total minimum cost: $0/month**

**Total with CAPTCHA solving: ~$1-3/month** (if needed)

---

## Support

If you have issues:
1. Check the Actions logs for error messages
2. Test locally to see detailed output
3. Verify Telegram credentials are correct
4. Make sure all secrets are set in GitHub

Common issues:
- "403 Forbidden" → Site blocking the bot (see CAPTCHA section above)
- "No products found" → Check if selectors need updating
- "Telegram failed" → Verify bot token and chat ID
