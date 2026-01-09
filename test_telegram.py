#!/usr/bin/env python3
"""
Quick script to test Telegram bot configuration
"""
import os
import sys
import requests

def test_telegram():
    """Test Telegram bot token and chat ID"""
    
    # Get credentials from environment
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if not bot_token:
        print("❌ TELEGRAM_BOT_TOKEN not set!")
        print("Set it with: export TELEGRAM_BOT_TOKEN='your_token'")
        return False
    
    if not chat_id:
        print("❌ TELEGRAM_CHAT_ID not set!")
        print("Set it with: export TELEGRAM_CHAT_ID='your_chat_id'")
        return False
    
    print(f"✅ Bot Token: {bot_token[:10]}...{bot_token[-5:]}")
    print(f"✅ Chat ID: {chat_id}")
    
    # Test sending a message
    print("\n📤 Sending test message...")
    
    api_url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
    
    try:
        response = requests.post(
            api_url,
            json={
                'chat_id': chat_id,
                'text': '🤖 Test message from Inventory Monitor Bot!\n\nIf you see this, your configuration is working correctly! ✅',
                'parse_mode': 'HTML'
            },
            timeout=10
        )
        
        response.raise_for_status()
        result = response.json()
        
        if result.get('ok'):
            print("✅ SUCCESS! Check your Telegram for the test message!")
            return True
        else:
            print(f"❌ Telegram API error: {result}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("🧪 Telegram Bot Configuration Test")
    print("=" * 60)
    
    success = test_telegram()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All tests passed! You're ready to go!")
    else:
        print("❌ Configuration issues found. Fix them and try again.")
    print("=" * 60)
    
    sys.exit(0 if success else 1)
