# DeepSeek Special - Session Context

**Project:** DeepSeek V3.2-Speciale CLI Chatbot
**Location:** ~/Claude/projects/Deepseek_special/
**Created:** 2025-12-01
**Status:** Phase 1 Complete

## Current Session State

**Last Updated:** 2025-12-01
**Session Focus:** Initial implementation complete
**Active Work:** Ready for user testing and API key setup

## Quick Notes

- Phase 1 implementation complete: all core components working
- Architecture designed for extensibility (plugin system for models and storage)
- Uses OpenAI SDK with DeepSeek's special endpoint (expires Dec 15, 2025)
- JSON storage for simplicity, SQLite planned for Phase 2
- Configuration-driven design enables adding models without code changes

## Configuration

**Default Model:** deepseek-speciale
**Storage:** JSON files in data/conversations/
**System Message:** "You are a helpful assistant specialized in complex reasoning tasks."

## API Details

**Endpoint:** https://api.deepseek.com/v3.2_speciale_expires_on_20251215
**Pricing:**
- Input: $0.55/1M tokens
- Output: $2.19/1M tokens

## Next Actions

1. User needs to obtain DeepSeek API key from https://platform.deepseek.com/
2. Run `python scripts/setup_api_key.py` to configure
3. Install dependencies: `pip install -r requirements.txt`
4. Start chatting: `python -m src.cli.main chat`

## Useful Commands

```bash
# Setup
cd ~/Claude/projects/Deepseek_special
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/setup_api_key.py

# Usage
python -m src.cli.main chat                    # Start new chat
python -m src.cli.main chat --load abc123      # Resume conversation
python -m src.cli.main list                    # List all conversations
python -m src.cli.main export abc123           # Export conversation
```

## Known Issues

None at this time - Phase 1 implementation complete.

## Future Enhancements (Phase 2)

- Model comparison (Speciale vs Standard)
- Batch testing for reasoning tasks
- SQLite storage backend
- Streaming responses
- Analytics dashboard
