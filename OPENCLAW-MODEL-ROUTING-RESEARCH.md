# OpenClaw Model Routing Architecture Research

## Your Situation

- MacBook 2024 M4 16GB RAM
- Using Opus 4.6 as main model → constantly hitting rate limits
- Building: personal dashboard, browser-controlled reservation booker (with Voice AI), eventually image/copy gen + scraping
- Goal: reduce costs drastically while routing tasks to models that can actually handle them

---

## 1. What is OpenClaw?

OpenClaw (formerly Clawdbot → Moltbot → OpenClaw) is an open-source personal AI agent by Peter Steinberger. 247K GitHub stars as of March 2026. It runs as a long-lived background process (the **Gateway**) and connects to messaging channels (WhatsApp, Telegram, Slack, Discord, Signal, iMessage, etc.).

Key facts:
- **Model-agnostic** — bring your own API keys for Claude, GPT, Gemini, Kimi, DeepSeek, or local models via Ollama
- **Skills ecosystem** — 13,700+ community skills on ClawHub
- **TypeScript-based** — designed for hackability
- **MCP support** — Model Context Protocol for sub-agent orchestration
- Config lives at `~/.openclaw/openclaw.json`

---

## 2. Model Pricing Comparison (March 2026)

### Tier 1: Premium (Research, Architecture, Complex Debugging)

| Model | Input/1M | Output/1M | Relative to Opus |
|-------|----------|-----------|------------------|
| **Claude Opus 4.6** | $5.00 | $25.00 | 1x (baseline) |
| **Claude Sonnet 4.6** | $3.00 | $15.00 | ~0.6x |

### Tier 2: Mid-Range (Coding, Analysis, Summaries)

| Model | Input/1M | Output/1M | Relative to Opus |
|-------|----------|-----------|------------------|
| **Kimi K2.5** | $0.60 | $2.50 | **~10x cheaper** |
| **Claude Haiku 4.5** | $1.00 | $5.00 | ~5x cheaper |
| **GPT-4.1-mini** | $0.40 | $1.60 | ~15x cheaper |

### Tier 3: Budget (Formatting, Status Checks, Heartbeats, Bulk)

| Model | Input/1M | Output/1M | Relative to Opus |
|-------|----------|-----------|------------------|
| **DeepSeek V3.2** | $0.27 | $0.42 | **~60x cheaper** |
| **DeepSeek V3.1** | $0.15 | $0.75 | ~33x cheaper |
| **GPT-4.1-nano** | ~$0.10 | ~$0.40 | ~60x cheaper |

### Cost Multipliers to Know
- **Prompt caching** (Anthropic): cache reads at 0.1x base price → huge savings for repeated context
- **Batch API** (Anthropic): 50% discount for async processing within 24hrs
- **DeepSeek cache hits**: $0.028/M (vs $0.28 cache miss) → 10x savings
- **Kimi auto-caching**: 75% reduction on repeated context, no config needed

---

## 3. Your Friend's Architecture ("Mo") — Validated

Your friend's setup is the proven pattern:

```
Kimi 2.5 (orchestrator/"Mo") → delegates to:
  ├── Opus 4.6     → deep research, complex architecture
  ├── Kimi 2.5     → light coding, general tasks
  └── Haiku 4.5    → heartbeats, status, formatting
```

This is smart because:
- Kimi K2.5 at $0.60/$2.50 is **~10x cheaper than Opus** and is "good enough" for orchestration
- It uses a MoE architecture (1T params, only 32B active per query) → fast + cheap
- OpenAI-compatible API → drop-in replacement, works natively with OpenClaw
- Starting a project with Claude Code on Opus then handing off to Mo is a great workflow

---

## 4. Recommended Architecture for YOUR Use Cases

### The "Mo" Config — Optimized for Your Stack

```
┌─────────────────────────────────────────────────────┐
│                  OpenClaw Gateway                     │
│                  (your MacBook M4)                    │
├─────────────────────────────────────────────────────┤
│                                                       │
│  ORCHESTRATOR: Kimi K2.5 ($0.60/$2.50 per M)        │
│  ├── Classifies every incoming task                  │
│  ├── Routes to the right model                       │
│  └── Handles light coding + general conversation     │
│                                                       │
│  WORKERS:                                             │
│  ┌─────────────────────────────────────────────┐     │
│  │ COMPLEX (5% of tasks)                        │     │
│  │ Model: Claude Opus 4.6                       │     │
│  │ Tasks: Deep research, complex debugging,     │     │
│  │        architecture decisions, novel problems │     │
│  └─────────────────────────────────────────────┘     │
│  ┌─────────────────────────────────────────────┐     │
│  │ MODERATE (15% of tasks)                      │     │
│  │ Model: Kimi K2.5 / Claude Sonnet 4.6        │     │
│  │ Tasks: Code generation, API integration,     │     │
│  │        analysis, summaries, browser control   │     │
│  └─────────────────────────────────────────────┘     │
│  ┌─────────────────────────────────────────────┐     │
│  │ ROUTINE (80% of tasks)                       │     │
│  │ Model: DeepSeek V3.2 / Haiku 4.5            │     │
│  │ Tasks: Heartbeats, cron checks, formatting,  │     │
│  │        status updates, simple file ops        │     │
│  └─────────────────────────────────────────────┘     │
│                                                       │
└─────────────────────────────────────────────────────┘
```

### Task-to-Model Mapping for Your Projects

| Your Task | Tier | Model | Why |
|-----------|------|-------|-----|
| Dashboard heartbeats/cron | ROUTINE | DeepSeek V3.2 | Pennies. Just checking status. |
| Dashboard UI updates | ROUTINE | Haiku 4.5 | Simple template/component work |
| Browser automation scripting | MODERATE | Kimi K2.5 | Good at agentic tasks, 10x cheaper |
| Reservation booking logic | MODERATE | Kimi K2.5 | Agentic flow, tool use capable |
| Voice AI integration research | COMPLEX | Opus 4.6 | Novel integration, needs deep reasoning |
| Architecture decisions | COMPLEX | Opus 4.6 | Worth the cost for getting it right |
| Scraping scripts | MODERATE | Kimi K2.5 or DeepSeek | Straightforward, well-documented patterns |
| Image gen prompting | MODERATE | Kimi K2.5 | Prompt crafting doesn't need Opus |
| Copy generation | MODERATE | Sonnet 4.6 | Claude writes better prose |
| Error debugging (hard) | COMPLEX | Opus 4.6 | Complex reasoning needed |
| Error debugging (simple) | ROUTINE | Haiku 4.5 | Stack trace → fix mapping |

### Estimated Monthly Cost (vs All-Opus)

Assuming ~100K tokens/day usage:

| Strategy | Est. Monthly Cost |
|----------|-------------------|
| All Opus 4.6 | ~$225/month |
| All Sonnet 4.6 | ~$135/month |
| **Hierarchical routing (recommended)** | **~$19-30/month** |
| All DeepSeek V3.2 | ~$5/month (but quality drops) |

**That's a 7-10x cost reduction** while keeping Opus available for when you actually need it.

---

## 5. OpenClaw Configuration (Actual Setup)

### Step 1: Install the model-hierarchy-skill

```bash
# Install the model-hierarchy skill
cp SKILL.md ~/.openclaw/skills/model-hierarchy/SKILL.md

# OR install the llmrouter skill from ClawHub
openclaw skill install openclaw/skills/llmrouter
```

### Step 2: Configure `~/.openclaw/openclaw.json`

```json
{
  "agents": {
    "defaults": {
      "model": {
        "primary": "moonshot/kimi-k2.5",
        "fallbacks": ["anthropic/claude-sonnet-4-6", "openai/gpt-4.1-mini"]
      },
      "models": {
        "moonshot/kimi-k2.5": { "alias": "Kimi" },
        "anthropic/claude-opus-4-6": { "alias": "Opus" },
        "anthropic/claude-sonnet-4-6": { "alias": "Sonnet" },
        "anthropic/claude-haiku-4-5": { "alias": "Haiku" },
        "deepseek/deepseek-chat": { "alias": "DeepSeek" }
      }
    }
  }
}
```

### Step 3: Use OpenRouter as your unified API gateway (optional but recommended)

Instead of managing 4 separate API keys, use OpenRouter as a single proxy:

```json
{
  "agents": {
    "defaults": {
      "model": {
        "primary": "openrouter/moonshot/kimi-k2.5",
        "fallbacks": ["openrouter/anthropic/claude-sonnet-4-6"]
      }
    }
  },
  "models": {
    "providers": {
      "openrouter": {
        "api": "openai-completions",
        "baseUrl": "https://openrouter.ai/api/v1",
        "apiKey": "sk-or-your-key-here"
      }
    }
  }
}
```

Benefits:
- One API key, one billing dashboard
- 290+ models available
- No markup on provider prices
- Auto-routing option (`openrouter/openrouter/auto`) picks cheapest capable model
- Built-in fallback/retry

### Step 4: Per-Skill Model Overrides

For skills that NEED a powerful model:

```json
{
  "skills": {
    "entries": {
      "research-agent": {
        "model": "anthropic/claude-opus-4-6"
      },
      "heartbeat-monitor": {
        "model": "deepseek/deepseek-chat"
      },
      "browser-automation": {
        "model": "moonshot/kimi-k2.5"
      }
    }
  }
}
```

---

## 6. Workflow Recommendation

### Phase 1: Project Bootstrap (Use Claude Code + Opus)
Start new projects with Claude Code on Opus 4.6. Get the architecture right, scaffold the project, make the hard decisions. This is where Opus earns its cost.

### Phase 2: Hand Off to "Mo" (Kimi K2.5 orchestrator)
Once the project structure exists, let your OpenClaw agent (Mo) take over for building out features. Kimi K2.5 is capable enough for:
- Following established patterns
- Implementing features within existing architecture
- Running browser automation flows
- Managing cron jobs and heartbeats

### Phase 3: Escalate When Stuck
When Mo hits something it can't solve → escalate to Opus. The model-hierarchy-skill or llmrouter skill can do this automatically based on task complexity classification.

### Your Specific Projects:

**Personal Dashboard:**
- Bootstrap with Opus → hand to Mo (Kimi K2.5)
- Heartbeats/cron monitoring → DeepSeek V3.2 (cheapest possible)
- UI work → Haiku 4.5

**Reservation Booker:**
- Architecture + Voice AI integration research → Opus
- Browser automation scripts → Kimi K2.5 (strong at agentic tasks)
- Booking flow logic → Kimi K2.5
- Error handling/retry logic → Haiku 4.5

**Future (Image Gen, Copy, Scraping):**
- Scraping → DeepSeek or Kimi (well-trodden patterns)
- Copy generation → Sonnet 4.6 (Claude writes the best prose)
- Image gen prompting → Kimi K2.5 (good enough)

---

## 7. Key Takeaways

1. **Your friend's architecture is correct.** Cheap orchestrator (Kimi) + expensive specialists (Opus) is the dominant pattern in 2026.

2. **Kimi K2.5 is the sweet spot** for an orchestrator — 10x cheaper than Opus, OpenAI-compatible API, strong agentic capabilities, built-in caching.

3. **OpenRouter simplifies everything** — one API key for all providers, no markup, auto-routing available.

4. **80/15/5 rule** — ~80% of tasks are routine (DeepSeek/Haiku), ~15% moderate (Kimi/Sonnet), ~5% complex (Opus). Route accordingly.

5. **Expected savings: ~$225/mo → ~$19-30/mo** for the same workload.

6. **Don't over-optimize** — use Opus freely for research and architecture decisions. The cost of a bad architecture decision far exceeds the $5/call for Opus to get it right.

---

## Sources

- [OpenClaw GitHub](https://github.com/openclaw/openclaw)
- [OpenClaw Configuration Docs](https://docs.openclaw.ai/gateway/configuration)
- [OpenClaw Architecture Overview](https://ppaolo.substack.com/p/openclaw-system-architecture-overview)
- [Model Hierarchy Skill](https://github.com/zscole/model-hierarchy-skill)
- [LLM Router Skill](https://playbooks.com/skills/openclaw/skills/llmrouter)
- [OpenRouter Integration Guide](https://openrouter.ai/docs/guides/guides/openclaw-integration)
- [Claude API Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Kimi K2.5 on OpenRouter](https://openrouter.ai/moonshotai/kimi-k2.5)
- [DeepSeek API Pricing](https://api-docs.deepseek.com/quick_start/pricing)
- [OpenRouter Pricing](https://openrouter.ai/pricing)
- [Multi-Model Agent Architecture Guide](https://earezki.com/ai-news/2026-02-27-building-ai-agents-with-multiple-models-a-practical-architecture-guide/)
- [210K Stars Article on OpenClaw Architecture](https://medium.com/@Micheal-Lanham/210-000-github-stars-in-10-days-what-openclaws-architecture-teaches-us-about-building-personal-ai-dae040fab58f)
- [ClawRouter](https://github.com/BlockRunAI/ClawRouter)
- [OpenClaw Custom Model Guide](https://blog.laozhang.ai/en/posts/openclaw-custom-model)
