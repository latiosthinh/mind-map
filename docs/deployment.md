# Deployment Guide

## 🐳 Docker Deployment (Recommended)

### Quick Start

```bash
# Start everything (PostgreSQL + Mind Map API)
docker-compose up -d

# Check it's running
curl http://localhost:8080/health
```

### Usage

```bash
# Store a memory
curl -X POST http://localhost:8080/remember \
  -H "Content-Type: application/json" \
  -d '{"content": "JWT uses RS256", "project": "myapp", "feature": "auth"}'

# Recall memories
curl "http://localhost:8080/think?query=auth&project=myapp"

# List projects
curl http://localhost:8080/projects
```

### Cloud Deployment

Deploy to any cloud with Docker support:

```bash
# Build and push image
docker build -t your-registry/mind-map:latest .
docker push your-registry/mind-map:latest

# Use cloud PostgreSQL (e.g., AWS RDS, Supabase)
docker run -d \
  -e MINDMAP_USE_POSTGRES=true \
  -e MINDMAP_DB_HOST=your-cloud-db.com \
  -e MINDMAP_DB_PASSWORD=secret \
  -p 8080:8080 \
  your-registry/mind-map:latest
```

### Connecting AI Agents to Cloud

Once deployed, configure your AI agent to use the HTTP API:

```python
# In your agent's code
MINDMAP_URL = "https://your-cloud-mindmap.com"

# Think
response = requests.get(f"{MINDMAP_URL}/think", params={"query": "auth", "project": "x"})

# Remember  
requests.post(f"{MINDMAP_URL}/remember", json={"content": "...", "project": "x"})
```

---

## Prerequisites

- Python 3.10+
- (Optional) PostgreSQL 15+ with pgvector extension

---

## Installation

### Basic Installation (SQLite)

```bash
# Clone the repository
git clone https://github.com/yourusername/mind-map.git
cd mind-map

# Install package
pip install -e .

# Initialize database
python -m mind_map.cli init
```

### Full Installation (with embeddings + PostgreSQL)

```bash
pip install -e ".[all]"
```

This installs:
- `sentence-transformers` - Real vector embeddings
- `psycopg2-binary` - PostgreSQL driver
- `mcp` - Model Context Protocol

---

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MINDMAP_USE_POSTGRES` | `false` | Use PostgreSQL instead of SQLite |
| `MINDMAP_DB_HOST` | `localhost` | PostgreSQL host |
| `MINDMAP_DB_PORT` | `5432` | PostgreSQL port |
| `MINDMAP_DB_NAME` | `mind_map` | Database name |
| `MINDMAP_DB_USER` | `postgres` | Database user |
| `MINDMAP_DB_PASSWORD` | `` | Database password |
| `MINDMAP_SQLITE_PATH` | `mind_map.db` | SQLite file path |

### Using SQLite (Default)

No configuration needed. Database is created automatically.

```bash
python -m mind_map.cli init
```

### Using PostgreSQL

1. Install PostgreSQL and pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

2. Set environment variables:

```bash
export MINDMAP_USE_POSTGRES=true
export MINDMAP_DB_HOST=localhost
export MINDMAP_DB_PASSWORD=your_password
```

3. Initialize:

```bash
python -m mind_map.cli init
```

---

## MCP Server Setup

### For Claude Code

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mind-map": {
      "command": "python",
      "args": ["-m", "mind_map.mcp.server"],
      "cwd": "D:/Project/mind-map"
    }
  }
}
```

### For Cursor

Add to your Cursor MCP settings:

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

### For Antigravity

The `.agent/workflows/memory.md` file is already included. Antigravity will automatically follow the memory protocol.

---

## Running as a Service

### Windows (Task Scheduler)

1. Create a batch file `run_mcp.bat`:

```batch
@echo off
cd D:\Project\mind-map
python -m mind_map.mcp.server
```

2. Add to Task Scheduler to run on startup.

### Linux (systemd)

Create `/etc/systemd/system/mind-map.service`:

```ini
[Unit]
Description=Mind Map MCP Server
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/mind-map
ExecStart=/usr/bin/python -m mind_map.mcp.server
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:

```bash
sudo systemctl enable mind-map
sudo systemctl start mind-map
```

---

## Verify Installation

```bash
# Check CLI works
python -m mind_map.cli --help

# Store a test memory
python -m mind_map.cli remember "Test memory" --project test

# Recall it
python -m mind_map.cli think "test" --project test
```

Expected output:

```
🧠 Thinking about: test
📦 Found 1 relevant memories:

1. [detail]
   Test memory
   ID: abc123...
```

---

## Troubleshooting

### "sentence-transformers not installed"

This is fine for development. Install for better search:

```bash
pip install sentence-transformers
```

### "mcp module not found"

Install MCP:

```bash
pip install mcp
```

### PostgreSQL connection error

Check your environment variables and ensure the database exists:

```sql
CREATE DATABASE mind_map;
```
