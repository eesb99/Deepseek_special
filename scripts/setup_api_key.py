#!/usr/bin/env python3
"""
Interactive DeepSeek API key setup script.

This script helps users configure their DeepSeek API key
with step-by-step instructions.
"""

import os
import sys
from pathlib import Path


def main():
    """Run interactive API key setup."""

    print("=" * 70)
    print("DeepSeek API Key Setup")
    print("=" * 70)
    print()

    # Check if .env already exists
    env_path = Path(".env")
    if env_path.exists():
        print("⚠️  Warning: .env file already exists!")
        overwrite = input("Do you want to overwrite it? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("Setup cancelled.")
            return

    # Display instructions
    print()
    print("Steps to get your DeepSeek API key:")
    print()
    print("1. Visit: https://platform.deepseek.com/")
    print("2. Sign up or log in to your account")
    print("3. Navigate to the 'API Keys' section")
    print("4. Click 'Create new API key'")
    print("5. Copy the key (it will only be shown once!)")
    print()
    print("-" * 70)
    print()

    # Get API key from user
    api_key = input("Paste your DeepSeek API key here: ").strip()

    if not api_key:
        print()
        print("❌ Error: API key cannot be empty")
        sys.exit(1)

    # Basic validation
    if not api_key.startswith("sk-"):
        print()
        print("⚠️  Warning: DeepSeek API keys typically start with 'sk-'")
        proceed = input("Continue anyway? (y/N): ").strip().lower()
        if proceed != 'y':
            print("Setup cancelled.")
            return

    # Save to .env file
    try:
        with open(".env", "w") as f:
            f.write(f"# DeepSeek API Configuration\n")
            f.write(f"# Created: {_get_timestamp()}\n")
            f.write(f"\n")
            f.write(f"DEEPSEEK_API_KEY={api_key}\n")
            f.write(f"\n")
            f.write(f"# Optional settings (uncomment to override defaults)\n")
            f.write(f"# DEFAULT_MODEL=deepseek-speciale\n")
            f.write(f"# STORAGE_BACKEND=json\n")
            f.write(f"# LOG_LEVEL=INFO\n")

        print()
        print("✅ API key saved to .env file")
        print()

    except IOError as e:
        print()
        print(f"❌ Error saving .env file: {e}")
        sys.exit(1)

    # Test connection (optional)
    print()
    test = input("Do you want to test the API connection? (Y/n): ").strip().lower()

    if test != 'n':
        _test_connection(api_key)

    # Display next steps
    print()
    print("=" * 70)
    print("Setup complete!")
    print("=" * 70)
    print()
    print("Next steps:")
    print()
    print("1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print()
    print("2. Start chatting:")
    print("   python -m src.cli.main chat")
    print()
    print("3. View help:")
    print("   python -m src.cli.main --help")
    print()


def _test_connection(api_key: str):
    """Test API connection with a simple request."""

    print()
    print("Testing API connection...")

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v3.2_speciale_expires_on_20251215"
        )

        # Make a simple test request
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "user", "content": "Say 'Hello, world!' if you can hear me."}
            ],
            max_tokens=50
        )

        print()
        print("✅ Connection successful!")
        print(f"Response: {response.choices[0].message.content}")

    except Exception as e:
        print()
        print(f"⚠️  Connection test failed: {e}")
        print("The API key was saved, but please verify it's correct.")


def _get_timestamp():
    """Get current timestamp as string."""
    from datetime import datetime
    return datetime.now().isoformat()


if __name__ == "__main__":
    main()
