# DeepSeek V3.2-Speciale CLI Chatbot

Production-quality CLI chatbot for DeepSeek API with extensible, modular architecture designed for future growth.

## Features

### Phase 1 (Current)
- ✅ Interactive multi-turn conversations
- ✅ Conversation persistence and resumption
- ✅ Token usage tracking and cost calculation
- ✅ Rich console formatting with markdown support
- ✅ Configuration-driven design (YAML)
- ✅ Plugin architecture for models and storage
- ✅ Clean separation of concerns
- ✅ Math question generation tools
- ✅ Mathematical proof verification
- ✅ Question storage and retrieval

### Phase 2 (Planned)
- ⏳ Model comparison (Speciale vs Standard, GPT, Claude)
- ⏳ Batch testing framework for reasoning tasks
- ⏳ SQLite storage backend
- ⏳ Analytics dashboard
- ⏳ Streaming responses

## Quick Start

### 1. Get DeepSeek API Key

1. Visit [https://platform.deepseek.com/](https://platform.deepseek.com/)
2. Sign up and create an API key
3. Save the key (starts with `sk-...`)

**Note:** V3.2-Speciale endpoint expires Dec 15, 2025, 15:59 UTC

### 2. Installation

```bash
# Navigate to project
cd ~/Claude/projects/Deepseek_special

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up API key (interactive)
python scripts/setup_api_key.py
```

### 3. Run Chat

```bash
# Start new conversation
python -m src.cli.main chat

# That's it! You're chatting with DeepSeek V3.2-Speciale
```

## Usage

### Interactive Chat Commands

Start a chat and use these commands:

```bash
# Basic commands
/exit     # Save conversation and quit
/stats    # Show conversation statistics
/clear    # Clear conversation history
/save     # Manually save conversation
/help     # Show all commands
```

### CLI Commands

```bash
# Start new conversation
python -m src.cli.main chat

# Resume existing conversation
python -m src.cli.main chat --load abc123

# Use custom system message
python -m src.cli.main chat --system "You are a math tutor"

# List all saved conversations
python -m src.cli.main list

# Export conversation as markdown
python -m src.cli.main export abc123 --format markdown

# Export as JSON
python -m src.cli.main export abc123 --format json
```

### Math Question Tools

```bash
# Generate a math question
python -m src.cli.main generate-question --difficulty hard --topic logic

# Generate without saving
python -m src.cli.main generate-question --difficulty medium --no-save

# Generate with all options
python -m src.cli.main generate-question \
    --difficulty expert \
    --topic "number theory" \
    --age-range "10-12" \
    --type puzzle \
    --constraints "use only basic arithmetic"

# Verify a mathematical proof
python -m src.cli.main verify-proof "What is 2+2?" --answer "4"

# Verify with rigorous proof
python -m src.cli.main verify-proof \
    "Prove that the square root of 2 is irrational" \
    --level rigorous

# List all generated questions
python -m src.cli.main list-questions

# Filter questions
python -m src.cli.main list-questions --difficulty hard --topic logic

# View a specific question
python -m src.cli.main view-question abc12345
```

## Architecture

```
CLI Layer → Conversation Manager → Model Provider → DeepSeek API
                ↓
        Storage Layer (JSON)
```

### Key Design Principles

**1. Plugin Architecture**
- Abstract interfaces for models and storage
- Swap implementations via configuration
- Add new models without code changes

**2. Configuration-Driven**
- Model parameters in `config/models.yaml`
- System settings in `config/settings.yaml`
- API keys in `.env` (never committed)

**3. Clean Separation of Concerns**
- Models: API client implementations
- Storage: Persistence layer
- Conversation: Business logic
- CLI: User interface

## Project Structure

```
~/Claude/projects/Deepseek_special/
├── src/
│   ├── models/              # Model abstraction layer
│   │   ├── base.py         # Abstract interface
│   │   ├── registry.py     # Factory and registry
│   │   └── deepseek_speciale.py
│   ├── storage/             # Persistence layer
│   │   ├── base.py
│   │   └── json_storage.py
│   ├── conversation/        # Conversation management
│   │   └── manager.py
│   ├── cli/                 # CLI interface
│   │   └── main.py
│   └── utils/               # Shared utilities
│
├── config/                  # Configuration files
│   ├── models.yaml
│   └── settings.yaml
│
├── data/                    # Conversation storage (gitignored)
│   └── conversations/
│
├── logs/                    # Application logs (gitignored)
├── scripts/                 # Utility scripts
│   └── setup_api_key.py
│
├── context/                 # Project context (per template)
│   ├── claude.md
│   ├── project.md
│   └── progress.md
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Configuration

### Models Configuration (`config/models.yaml`)

Define available models and their parameters:

```yaml
models:
  deepseek-speciale:
    provider: deepseek_speciale
    model_name: deepseek-chat
    max_tokens: 32000
    temperature: 1.0
    # ... other settings
```

### System Settings (`config/settings.yaml`)

System-wide configuration:

```yaml
storage:
  backend: json
  path: ./data/conversations

cli:
  default_model: deepseek-speciale
  show_token_usage: true
```

### Environment Variables (`.env`)

Store API keys securely (never commit this file!):

```bash
DEEPSEEK_API_KEY=sk-your-api-key-here
```

## Extending the System

### Add a New Model Provider

**Step 1:** Create provider implementation

```python
# src/models/gpt_provider.py
from .base import ModelProvider

class GPTProvider(ModelProvider):
    # Implement abstract methods
    pass
```

**Step 2:** Add to configuration

```yaml
# config/models.yaml
models:
  gpt-4:
    provider: gpt
    model_name: gpt-4-turbo-preview
    # ... settings
```

**Step 3:** Update registry to recognize new provider type

```python
# src/models/registry.py
elif provider_type == 'gpt':
    provider = self._create_gpt(model_config)
```

**Step 4:** Use immediately!

```bash
python -m src.cli.main chat --model gpt-4
```

### Switch Storage Backend

Simply change the configuration:

```yaml
# config/settings.yaml
storage:
  backend: sqlite  # Changed from 'json'
  path: ./data/deepseek.db
```

No code changes needed!

## Cost Tracking

### DeepSeek V3.2-Speciale Pricing

- **Input:** $0.55 per 1M tokens
- **Output:** $2.19 per 1M tokens

Token usage and costs are displayed after each message and can be viewed with `/stats`.

## Development

### Running Tests (Phase 2)

```bash
pytest tests/
```

### Code Structure

- **Models:** Abstract `ModelProvider` interface
- **Storage:** Abstract `ConversationStorage` interface
- **Registry:** Factory pattern for model creation
- **Manager:** Orchestrates conversation flow
- **CLI:** User interface with Click and Rich

## Troubleshooting

### "DEEPSEEK_API_KEY environment variable not set"

Run the setup script:

```bash
python scripts/setup_api_key.py
```

Or manually create `.env`:

```bash
echo "DEEPSEEK_API_KEY=sk-your-key" > .env
```

### "Module not found" errors

Make sure you're in the project directory and virtual environment is activated:

```bash
cd ~/Claude/projects/Deepseek_special
source venv/bin/activate
python -m src.cli.main chat
```

### Conversations not saving

Check that `data/conversations/` directory exists and has write permissions.

## Important Notes

- **V3.2-Speciale endpoint expires Dec 15, 2025, 15:59 UTC**
- After expiration, switch to standard endpoint in `config/models.yaml`
- Conversations are auto-saved after each message
- All data stored locally in `data/` directory
- No data sent to external services except DeepSeek API

## Roadmap

### Phase 2 (2-3 weeks)
- [ ] Implement DeepSeek Standard provider
- [ ] Add model comparison feature
- [ ] Create batch testing framework
- [ ] Add SQLite storage backend

### Phase 3 (Future)
- [ ] Streaming responses
- [ ] Web UI (optional)
- [ ] Analytics dashboard
- [ ] Support for additional models (GPT, Claude, Gemini)

## License

MIT License

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review configuration files
3. Check logs in `logs/deepseek.log`

## Acknowledgments

- Built with [OpenAI SDK](https://github.com/openai/openai-python) (DeepSeek-compatible)
- CLI powered by [Click](https://click.palletsprojects.com/)
- Beautiful output with [Rich](https://rich.readthedocs.io/)
- Configuration with [PyYAML](https://pyyaml.org/)

---

**Version:** 1.0.0 (Phase 1)
**Last Updated:** 2025-12-01
**Status:** Production-ready ✅
