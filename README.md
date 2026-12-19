<div align="center">

# 🤖 ARIA
### Adaptive Reasoning Intelligent Assistant

**A voice-first, autonomous AI agent for Windows — say "Hey Aria", and it listens, thinks, acts on your PC, and talks back.**

<p>
  <img src="https://img.shields.io/badge/version-2.0.0-6E40C9?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/LLMs-Groq%20%C2%B7%20NVIDIA%20NIM%20%C2%B7%20Ollama-76B900?style=for-the-badge" alt="LLMs" />
  <img src="https://img.shields.io/badge/Memory-Supabase%20pgvector-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase" />
</p>

[Features](#-features) · [How it works](#-how-it-works) · [AI models](#-ai-models) · [Quick start](#-quick-start) · [Project structure](#-project-structure) · [Roadmap](#-roadmap)

</div>

---

## ✨ Overview

**ARIA** is a personal AI assistant that runs on your own Windows laptop. It combines a **hands-free voice pipeline**, a **ReAct reasoning agent** with real tool calling, **long-term vector memory**, and a **multi-provider model gateway** that automatically falls back between cloud models — and to a fully **offline local model** when there is no internet.

It is built entirely on **free-tier model APIs** (Groq, NVIDIA NIM) plus local models, so it can run at **zero cost**.

<div align="center">
  <img src="docs/architecture/aria_v2_architecture.png" alt="ARIA architecture" width="90%" />
</div>

---

## 🚀 Features

| | Capability | Details |
|:-:|---|---|
| 🎙️ | **"Hey Aria" wake word** | Always-on offline keyword spotting with Vosk (grammar-restricted, confidence-gated), with openWakeWord as a fallback engine |
| 🗣️ | **Natural voice conversation** | Groq Whisper speech-to-text, sentence-by-sentence streaming Edge-TTS replies |
| ✋ | **Barge-in** | Interrupt ARIA mid-sentence — playback stops instantly; a stricter threshold stops its own voice from re-triggering it |
| 🧠 | **ReAct agent** | Plans multi-step goals, calls typed tools, checks results, and recovers from failed steps |
| 🔀 | **Model gateway with fallback** | Routes each request by intent and cascades across providers (Groq → NVIDIA NIM → Gemini → local Ollama) |
| 📴 | **Works offline** | Auto-starts the local Ollama server and picks the best installed model; memory falls back to a local SQLite cache |
| 👁️ | **Screen vision** | "What's on my screen?" — captures the display and reasons over it with NVIDIA vision models |
| 💾 | **Long-term memory (RAG)** | Local `all-MiniLM-L6-v2` embeddings, Supabase pgvector search, recency + importance scoring, knowledge-graph links |
| 🛠️ | **PC & app control** | Files, system stats, Spotify/media keys, browser automation (Playwright), YouTube summaries, Gmail, Google Calendar, WhatsApp |
| 📱 | **Remote control via Discord** | Command your PC from your phone through a whitelisted Discord bot |
| 🛡️ | **Safety & policy engine** | AI safety filter on requests, risk levels for every tool, spoken confirmation before risky actions, prompt-injection boundaries |
| ⏰ | **Scheduler & notifications** | Reminders and recurring jobs, delivered by voice, Discord, or desktop notification |

---

## 🧩 How it works

```mermaid
flowchart LR
    A["🎙️ 'Hey Aria'<br/>Vosk wake word"] --> B["📝 Speech-to-text<br/>Groq Whisper"]
    B --> C{"🛡️ Safety filter<br/>gpt-oss-safeguard"}
    C -->|safe| D["🧠 Orchestrator<br/>+ memory recall"]
    D --> E["🔀 Model router<br/>intent → model"]
    E --> F["🤖 ReAct agent<br/>think → act → observe"]
    F <--> G["🛠️ Tool registry<br/>PC · web · apps"]
    F --> H["🗣️ Streaming TTS<br/>Edge-TTS"]
    D <--> M[("💾 Memory<br/>Supabase pgvector<br/>+ SQLite cache")]
```

**Provider cascade:** if a model fails or times out, the gateway moves to the next provider automatically:

```
Groq  ──►  NVIDIA NIM  ──►  Google Gemini  ──►  Ollama (local, offline)
```

Full design notes: [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)

---

## 🤖 AI models

| Role | Primary model | Fallback |
|---|---|---|
| Chat & main brain | `openai/gpt-oss-120b` (Groq) | `nemotron-3.5-lightning-30b-a3b` (NVIDIA NIM) |
| Coding & reasoning | `openai/gpt-oss-120b` (Groq) | `nemotron-3.5-super-vl-120b-a12b` (NIM) · DeepSeek if a paid key is set |
| Screen vision | `nemotron-3.5-super-vl-120b-a12b` (NIM) | `nemotron-3-nano-omni-30b-a3b-reasoning` (NIM) → `gemini-3.5-flash-lite` |
| Safety filter | `openai/gpt-oss-safeguard-20b` (Groq) | `llama-3.1-nemotron-safety-guard-8b-v3` (NIM) |
| Speech-to-text | `whisper-large-v3-turbo` (Groq) | `faster-whisper small.en` (local) |
| Text-to-speech | Edge-TTS `en-US-GuyNeural` | — |
| Wake word | Vosk `small-en-us-0.15` ("Hey Aria") | openWakeWord |
| Memory embeddings | `all-MiniLM-L6-v2` (local, 384-dim) | — |
| Offline brain | `llama3.1:8b` (Ollama) | next best installed Ollama model |

Check every model live with one command: `scripts\check_models.bat`

---

## ⚡ Quick start

**Requirements:** Windows 10/11 · Python 3.11 · a microphone and speakers

```powershell
# 1. Get the code
git clone https://github.com/SettyBhavithav/ARIA-Adaptive-Reasoning-Intelligent-Assistant-.git
cd ARIA-Adaptive-Reasoning-Intelligent-Assistant-

# 2. Install
pip install -e .
playwright install chromium

# 3. Add your API keys
copy .env.example .env
notepad .env

# 4. One-time "Hey Aria" setup (downloads a ~40 MB speech model)
scripts\setup_vosk.bat

# 5. (Optional) Check that every model responds
scripts\check_models.bat

# 6. Start ARIA
start_aria.bat
```

Then say **"Hey Aria"** and ask anything.

### 🔑 API keys (all have free tiers)

| Key | Needed? | Get it from |
|---|---|---|
| `GROQ_API_KEY` | **Required** — main brain, speech-to-text, safety | [console.groq.com](https://console.groq.com) |
| `NIM_API_KEY` | Recommended — vision and backup models | [build.nvidia.com](https://build.nvidia.com) |
| `GEMINI_API_KEY` | Optional — extra vision fallback | [aistudio.google.com](https://aistudio.google.com) |
| `SUPABASE_URL` / `SUPABASE_KEY` | Optional — cloud memory (local SQLite is used without it) | [supabase.com](https://supabase.com) |
| `DISCORD_BOT_TOKEN` | Optional — remote control from your phone | [discord.com/developers](https://discord.com/developers/applications) |
| `DEEPSEEK_API_KEY` | Optional — paid; used for coding/reasoning when set | [platform.deepseek.com](https://platform.deepseek.com) |

For fully offline use, install [Ollama](https://ollama.com) and run `ollama pull llama3.1:8b` — ARIA starts the Ollama server by itself.

> [!CAUTION]
> Never commit your `.env` file. It is excluded by `.gitignore`, along with credentials, local databases, and logs.

### Useful commands

```powershell
python aria.py health          # live health report of every subsystem
scripts\test_wakeword.bat      # test how well the wake word hears your voice
pytest                         # run the offline test suite
pytest -m integration          # live tests (need Supabase keys)
```

---

## 🛡️ Safety by design

- **Safety filter** — every request is screened by a safety model before the agent acts.
- **Risk levels** — each tool has a risk level; risky actions (deleting files, closing apps, sending email) need your spoken confirmation first.
- **Prompt-injection defence** — web pages, emails, and files are wrapped as untrusted data, so text inside them can't take control of the agent.
- **Data isolation** — Supabase Row-Level Security keeps each user's memories private; keys stay in your local `.env`.
- **Audit log** — tool calls are recorded for review.

---

## 📁 Project structure

```
ARIA/
├── aria.py               # Entry point  (python aria.py / python aria.py health)
├── start_aria.bat        # Double-click launcher
├── SOUL.md               # ARIA's personality & system prompt
├── agents/               # Specialist agents: conversation, browser, email, calendar, computer, Discord…
├── api/                  # FastAPI server
├── app/                  # Bootstrap and main voice loop
├── core/                 # Config, orchestrator, planner (ReAct), intent, health checks
├── memory/               # Embeddings, RAG, reranker, knowledge graph
├── models/               # Model gateway, router, providers (Groq, NIM, Gemini, DeepSeek, Ollama)
│   └── wakeword/         # "Hey Aria" openWakeWord model
├── notifications/        # Voice / Discord / desktop notifications
├── observability/        # Structured logs, metrics, audit trail
├── scheduler/            # Reminders and recurring jobs
├── security/             # Auth, policy engine, confirmations, prompt-injection defence
├── storage/              # Supabase client, SQLite cache, SQL migrations
├── tools/                # Tool registry: browser, files, media, system, vision, YouTube, email, WhatsApp
├── voice/                # Wake word, STT, TTS, voice activity detection, barge-in
├── scripts/              # Setup & diagnostic tools (models, wake word, Vosk)
├── tests/                # Unit, security, agent, voice and integration tests
└── docs/                 # Architecture, agents, tools, memory, voice, security, troubleshooting
```

---

## 🗺️ Roadmap

- [x] Voice pipeline with "Hey Aria" wake word and barge-in
- [x] Multi-provider model gateway on free-tier models, with offline fallback
- [x] Long-term memory, screen vision, safety filter, PC automation
- [ ] Desktop app window — chat + voice, with a first-run screen to enter API keys
- [ ] One-click Windows installer via GitHub Releases
- [ ] Product website with a download page

---

## 📚 Documentation

| Doc | What's inside |
|---|---|
| [Architecture](docs/architecture/ARCHITECTURE.md) | Full system design and diagrams |
| [Agents](docs/AGENTS.md) · [Tools](docs/TOOLS.md) | The agents and every tool ARIA can use |
| [Memory](docs/MEMORY.md) · [Voice](docs/VOICE.md) | RAG memory and the voice pipeline |
| [Security](docs/SECURITY.md) | Policy engine and safety model |
| [Deployment](docs/DEPLOYMENT.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) | Running and fixing ARIA |

---

<div align="center">

Built by **[Setty Bhavithav](https://github.com/SettyBhavithav)**

⭐ If you like ARIA, give it a star!

</div>
