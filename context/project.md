# DeepSeek Special - Project Decisions & Findings

**Project:** DeepSeek V3.2-Speciale CLI Chatbot
**Timeline:** Phase 1 implemented Dec 1, 2025
**Purpose:** Production-quality CLI chatbot with extensible architecture for future growth

## Key Decisions

### Architecture Decisions

**Decision 1: Modular Plugin Architecture**
- **Rationale:** Production tool that will grow over time, needs solid foundation
- **Implementation:** Abstract interfaces for models and storage
- **Benefit:** Can add new models/features without refactoring existing code
- **Trade-off:** More upfront design vs simpler single-file approach

**Decision 2: Configuration-Driven Design**
- **Rationale:** Enable non-developers to customize, easy A/B testing
- **Implementation:** YAML files for models and settings
- **Benefit:** Add new models by editing config, no code changes
- **Trade-off:** Two places to check (code + config) vs single source

**Decision 3: JSON Storage (Phase 1)**
- **Rationale:** Simple, human-readable, git-friendly, zero setup
- **Implementation:** One JSON file per conversation
- **Benefit:** Easy to inspect, version control, debug
- **Trade-off:** Slower queries, but irrelevant for personal use
- **Migration Path:** SQLite interface ready for Phase 2

**Decision 4: OpenAI SDK for DeepSeek**
- **Rationale:** Official DeepSeek support, handles retries, well-documented
- **Implementation:** Base URL override to DeepSeek endpoint
- **Benefit:** Reliable, tested, maintained
- **Based on:** kimi-k2-mvp successful pattern

### Feature Prioritization

**Phase 1 Focus: Interactive Chat**
- Multi-turn conversation with context
- Conversation persistence (save/load)
- Token tracking and cost calculation
- CLI commands and rich formatting

**Deferred to Phase 2:**
- Model comparison (Speciale vs Standard)
- Batch testing framework
- SQLite storage
- Analytics dashboard
- Streaming responses

**Rationale:** User needs working chat within one week, but architecture must support future growth without refactoring.

## Technical Findings

### DeepSeek API

**Endpoint Types:**
1. V3.2-Speciale (advanced reasoning, expires Dec 15, 2025)
   - URL: https://api.deepseek.com/v3.2_speciale_expires_on_20251215
   - No tool calling support
   - Same pricing as V3.2

2. V3.2 Standard (general use, permanent)
   - URL: https://api.deepseek.com
   - Tool calling supported
   - Lower pricing

**Pricing Comparison:**
- Speciale: $0.55 input, $2.19 output per 1M tokens
- Standard: $0.14 input, $0.28 output per 1M tokens

### Project Patterns Learned

**From COGS_tracking:**
- SQLite context manager pattern (for Phase 2)
- Pydantic models for validation (Phase 2)
- Dashboard architecture (Phase 2+)

**From template-simple:**
- Context file structure (claude.md, project.md, progress.md)
- Minimal but complete project template

## Lessons Learned

1. **Plan before code:** Multi-agent planning (simplicity, production, extensibility) helped identify optimal path
2. **User-driven prioritization:** Understanding timeline, use case, and growth expectations shaped architecture
3. **Phased delivery:** Production architecture + minimal features better than MVP that needs rewrite
4. **Configuration over code:** YAML configs make system more flexible and maintainable

## Critical Dependencies

**Python Packages:**
- openai >= 1.12.0 (DeepSeek-compatible API client)
- click >= 8.1.0 (CLI framework)
- rich >= 13.7.0 (Beautiful console output)
- pyyaml >= 6.0 (Configuration files)
- python-dotenv >= 1.0.0 (Environment variables)
- pydantic >= 2.5.0 (Data validation)

## File Organization

```
src/models/          # Model provider abstraction
  - base.py          # Abstract interface
  - registry.py      # Factory pattern
  - deepseek_speciale.py

src/storage/         # Persistence layer
  - base.py          # Abstract interface
  - json_storage.py  # JSON implementation

src/conversation/    # Business logic
  - manager.py       # Orchestration

src/cli/            # User interface
  - main.py         # Entry point

config/             # Configuration
  - models.yaml
  - settings.yaml
```

## Changes Log

### 2025-12-01 - Phase 1 Implementation
- Created complete project structure
- Implemented model abstraction layer
- Implemented DeepSeek Speciale provider
- Created model registry system
- Implemented JSON storage backend
- Created conversation manager
- Built CLI with Click and Rich
- Added API key setup script
- Wrote comprehensive README

### Future Changes

Will track Phase 2 changes here when implemented.
