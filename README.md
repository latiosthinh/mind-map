# 🧠 Mind Map

**A brain-like memory system for AI agents.**

Think like a human: `Project → Feature → Files → Why/How`

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/MCP-compatible-green.svg" alt="MCP Compatible">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License">
</p>

---

## 🎯 What is this?

AI agents (like Cursor, Claude Code, Antigravity) work on many projects but **forget everything between sessions**. Mind Map gives them a persistent memory that:

- 🔍 **Recalls** relevant context when starting a task
- 💾 **Stores** what it learns after completing work
- 🔗 **Connects** related concepts (cause → effect, problem → solution)
- 📂 **Organizes** by project, feature, and file hierarchy

```
Agent: "What do I know about auth in project_x?"
         ↓
Mind Map: "JWT uses RS256, tokens expire in 24h, 
           previous bug was clock drift"
```

---

## ⚡ Quick Start

```bash
# Install
pip install -e ".[all]"

# Initialize database
python -m mind_map.cli init

# Store a memory
python -m mind_map.cli remember "JWT uses RS256 signing" --project myapp --feature auth

# Recall memories
python -m mind_map.cli think "authentication" --project myapp
```

---

## 🤖 AI Agent Integration

### For Claude Code / Cursor / Antigravity

Add to your MCP settings:

```json
{
  "mcpServers": {
    "mind-map": {
      "command": "python",
      "args": ["-m", "mind_map.mcp.server"],
      "cwd": "/path/to/mind-map"
    }
  }
}
```

Your AI agent now has access to:

| Tool | Description |
|------|-------------|
| `brain_remember` | Store a memory |
| `brain_think` | Recall relevant context |
| `brain_connect` | Link related memories |
| `brain_list_projects` | List all projects |
| `brain_list_features` | List features in a project |

See [Agent Instructions](docs/agent-instructions.md) for the full prompt template.

---

## 🧩 How It Works

```
┌─────────────────────────────────────────────────────┐
│              🧠 Human Thinking Model                │
├─────────────────────────────────────────────────────┤
│                                                     │
│   "I'm fixing auth in Project X"                    │
│                                                     │
│   ┌──────────┐                                      │
│   │ PROJECT  │  → Which project?                    │
│   └────┬─────┘                                      │
│        ↓                                            │
│   ┌──────────┐                                      │
│   │ FEATURE  │  → What feature?                     │
│   └────┬─────┘                                      │
│        ↓                                            │
│   ┌──────────┐                                      │
│   │  FILES   │  → What files?                       │
│   └────┬─────┘                                      │
│        ↓                                            │
│   ┌──────────┐                                      │
│   │ WHY/HOW  │  → Why it works? What caused it?     │
│   └──────────┘                                      │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📖 Documentation

- 📘 [Deployment Guide](docs/deployment.md) - How to deploy
- 🤖 [Agent Instructions](docs/agent-instructions.md) - AI prompt template
- 📐 [Architecture](/.idea/plan.md) - Technical design

---

## 🐍 Python API

```python
from mind_map import BrainMemory

brain = BrainMemory()

# Store memories
brain.remember(
    "JWT tokens expire after 24 hours",
    project="myapp",
    feature="auth",
    file="jwt.config"
)

# Think/recall context
thought = brain.think("why did login fail?", project="myapp")
print(thought.summary)

# Connect related memories
brain.connect(bug_id, fix_id, "FIXED_BY")
```

---

## 🛠️ CLI Reference

```bash
# Initialize database
python -m mind_map.cli init

# Store a memory
python -m mind_map.cli remember "content" --project NAME --feature FEAT --type TYPE

# Recall memories
python -m mind_map.cli think "query" --project NAME --top-k 5

# Connect memories
python -m mind_map.cli connect SOURCE_ID TARGET_ID --relationship caused_by

# List projects/features
python -m mind_map.cli list-projects
python -m mind_map.cli list-features --project NAME

# Start MCP server
python -m mind_map.cli serve
```

---

## 📦 Project Structure

```
mind_map/
├── core/           # Data models (MemoryNode, Edge)
├── db/             # Database layer (SQLite/PostgreSQL)
├── brain/          # Memory logic + embeddings
└── mcp/            # MCP server for AI agents
```

---

## 🚀 Roadmap

- [x] Phase 1: Core memory system
- [x] Phase 2: Semantic vector search (sentence-transformers)
- [x] Phase 3: MCP tools + CLI + HTTP API
- [x] Phase 4: Auto-memory (workflow templates)
- [x] Phase 5: Docker deployment

**All phases complete! 🎉**

---

## 📄 License

MIT
