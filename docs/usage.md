# Usage Guide

## Core Concepts

### Memory Hierarchy

Mind Map organizes memories in a hierarchy that mirrors human thinking:

```
PROJECT
   └── FEATURE
         └── FILE
               └── DETAIL / DECISION / CAUSE / FIX
```

### Memory Types

| Type | Use For |
|------|---------|
| `detail` | General information, patterns, facts |
| `decision` | Choices made and their reasoning |
| `cause` | Root causes of problems |
| `effect` | Outcomes and consequences |
| `fix` | Solutions applied to problems |

---

## CLI Usage

### Storing Memories

```bash
# Basic
python -m mind_map.cli remember "Content to remember" --project myapp

# With feature
python -m mind_map.cli remember "JWT uses RS256" --project myapp --feature auth

# With file reference
python -m mind_map.cli remember "Validation logic" --project myapp --feature auth --file auth.py

# With type
python -m mind_map.cli remember "Fixed by adding timeout" --project myapp --type fix
```

### Recalling Memories

```bash
# Search within a project
python -m mind_map.cli think "authentication" --project myapp

# Limit results
python -m mind_map.cli think "login" --project myapp --top-k 3
```

### Connecting Memories

```bash
# Get memory IDs from think output first
python -m mind_map.cli connect abc123 def456 --relationship caused_by
```

Relationships:
- `caused_by` - A was caused by B
- `leads_to` - A leads to B
- `relates_to` - A relates to B
- `fixed_by` - Problem A was fixed by B
- `references` - A references B

### Listing

```bash
# All projects
python -m mind_map.cli list-projects

# Features in a project
python -m mind_map.cli list-features --project myapp
```

---

## Python API Usage

### Basic Operations

```python
from mind_map import BrainMemory
from mind_map.core.types import NodeType, EdgeType

brain = BrainMemory()

# Store
memory_id = brain.remember(
    content="JWT tokens expire after 24 hours",
    project="myapp",
    feature="auth",
    file="jwt.config",
    node_type=NodeType.DETAIL
)

# Recall
thought = brain.think("token expiry", project="myapp", top_k=5)
for node in thought.nodes:
    print(f"[{node.node_type.value}] {node.content}")

# Connect
brain.connect(bug_id, fix_id, EdgeType.FIXED_BY)
```

### Working with ThoughtChain

```python
thought = brain.think("auth problems", project="myapp")

# Get summary
print(thought.summary)

# Access nodes directly
for node in thought.nodes:
    print(f"ID: {node.id}")
    print(f"Content: {node.content}")
    print(f"Feature: {node.feature}")
    print(f"Score: {node.activation}")
```

---

## AI Agent Usage

### Cursor / Claude Code

Once MCP is configured, your AI can:

```
User: "Fix the login bug in myapp"

AI: [Calls brain_think("login bug", project="myapp")]
    → Receives: "Auth uses JWT", "Clock drift caused expiry before"

AI: <Fixes the bug with context>

AI: [Calls brain_remember("Fixed login by refreshing expired tokens", 
     project="myapp", feature="auth", type="fix")]
```

### Antigravity

Follows `.agent/workflows/memory.md` automatically.

---

## Best Practices

### 1. Use Consistent Project Names

```bash
# Good - consistent
--project myapp
--project myapp

# Bad - inconsistent
--project myapp
--project my-app
--project MyApp
```

### 2. Be Specific with Features

```bash
# Good
--feature auth
--feature payment
--feature user-profile

# Too vague
--feature backend
--feature code
```

### 3. Store Causality

When fixing bugs, store both the cause and the fix:

```bash
# Store cause
python -m mind_map.cli remember "Clock drift caused JWT tokens to expire early" \
  --project myapp --feature auth --type cause

# Store fix  
python -m mind_map.cli remember "Added 5 minute tolerance to JWT validation" \
  --project myapp --feature auth --type fix

# Connect them
python -m mind_map.cli connect <cause_id> <fix_id> --relationship fixed_by
```

### 4. Query Before Starting Work

Always recall context before making changes:

```bash
python -m mind_map.cli think "what I'm about to work on" --project myapp
```
