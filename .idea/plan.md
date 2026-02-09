# AI Agent Memory System: Design Plan

**Goal**: Build a memory system that thinks like a human brain — traversing from Project → Feature → Files → Why/How.

---

## Human Thinking Model

```mermaid
flowchart TB
    subgraph thinking["🧠 How Your Brain Works"]
        Q["I'm working on authentication issue in Project X"]
        
        Q --> P["STEP 1: PROJECT<br/>Which project? → Project X"]
        P --> F["STEP 2: FEATURE<br/>What feature? → Authentication"]
        F --> FI["STEP 3: FILES<br/>What files? → auth.py, login.tsx, jwt.config"]
        FI --> W["STEP 4: WHY/HOW<br/>Why it broke? → JWT expired → clock drift<br/>How it works? → RS256 → validates with public key"]
    end
    
    style Q fill:#e1f5fe
    style P fill:#fff3e0
    style F fill:#e8f5e9
    style FI fill:#fce4ec
    style W fill:#f3e5f5
```

---

## Hierarchical Graph Structure

```mermaid
graph TB
    PX["🗂️ Project X"] --> Auth["🔐 Auth"]
    PX --> Payment["💳 Payment"]
    PX --> UI["🎨 UI"]
    
    Auth --> AuthPy["📄 auth.py"]
    Auth --> LoginTsx["📄 login.tsx"]
    Auth --> JwtConfig["📄 jwt.config"]
    
    AuthPy --> RS256["Uses RS256"]
    JwtConfig --> Expiry["24h expiry"]
    
    RS256 --> Secure["Secure but slow"]
    Expiry -->|CAUSED_BY| ClockDrift["⚠️ Token bug: clock drift"]
    
    style PX fill:#1976d2,color:#fff
    style Auth fill:#388e3c,color:#fff
    style Payment fill:#388e3c,color:#fff
    style UI fill:#388e3c,color:#fff
    style AuthPy fill:#7b1fa2,color:#fff
    style LoginTsx fill:#7b1fa2,color:#fff
    style JwtConfig fill:#7b1fa2,color:#fff
    style ClockDrift fill:#d32f2f,color:#fff
```

---

## Memory Node Types

| Level | Type | Example | Connects To |
|-------|------|---------|-------------|
| 1 | `PROJECT` | "Project X" | Features |
| 2 | `FEATURE` | "Authentication" | Files, Decisions |
| 3 | `FILE` | "auth.py" | Details, Changes |
| 4 | `DETAIL` | "Uses RS256 algorithm" | Causes, Effects |
| 5 | `CAUSE` | "Clock drift caused expiry" | Other causes |

---

## Query Flow (Mimics Thinking)

```mermaid
flowchart LR
    Query["Why did auth break<br/>in Project X?"]
    
    Query --> Step1["1️⃣ Start at PROJECT<br/>'Project X'"]
    Step1 --> Step2["2️⃣ Vector search FEATURE<br/>matching 'auth'"]
    Step2 --> Step3["3️⃣ Expand to<br/>related FILES"]
    Step3 --> Step4["4️⃣ Trace CAUSED_BY<br/>edges"]
    Step4 --> Result["✅ JWT expired due to<br/>clock drift in jwt.config"]
    
    style Query fill:#e3f2fd
    style Result fill:#c8e6c9
```

---

## API Design

```python
class BrainMemory:
    # Store with hierarchy
    def remember(
        self,
        content: str,
        project: str,
        feature: str = None,
        file: str = None,
        type: str = "detail"  # detail, decision, cause, effect
    ) -> str
    
    # Think like a brain
    def think(
        self,
        query: str,
        project: str,
        depth: int = 4  # How deep to traverse
    ) -> ThoughtChain
```

### Usage

```python
brain = BrainMemory()

# Store memories in hierarchy
brain.remember("Uses RS256 for JWT signing", project="x", feature="auth", file="jwt.config")
brain.remember("Clock drift caused token expiry", project="x", feature="auth", type="cause")

# Think about a problem
thought = brain.think("why did auth break?", project="x")
# Returns: Project X → Auth feature → jwt.config → Clock drift caused expiry
```

---

## How AI Agent Uses The Context

```mermaid
sequenceDiagram
    participant User
    participant Agent as AI Agent
    participant Memory as BrainMemory
    participant DB as PostgreSQL

    User->>Agent: "Fix the auth bug in Project X"
    
    Note over Agent: Agent needs context...
    
    Agent->>Memory: think("auth bug", project="x")
    Memory->>DB: 1. Filter by project_id="x"
    Memory->>DB: 2. Vector search "auth bug"
    Memory->>DB: 3. Traverse graph edges
    DB-->>Memory: Return thought chain
    Memory-->>Agent: Context: "JWT uses RS256, clock drift caused expiry"
    
    Note over Agent: Agent now has context!
    
    Agent->>User: "I found the issue. The JWT token expired due to..."
```

### MCP Tools (for Claude Code / Cursor)

The AI agent uses **MCP tools** to interact with memory:

```python
# Tool 1: Remember context
@mcp_tool
def brain_remember(content: str, project: str, feature: str = None, file: str = None):
    """Store a memory in the brain"""
    return brain.remember(content, project, feature, file)

# Tool 2: Think/Recall context
@mcp_tool  
def brain_think(query: str, project: str, depth: int = 4):
    """Recall relevant context by thinking through the hierarchy"""
    return brain.think(query, project, depth)

# Tool 3: Connect memories
@mcp_tool
def brain_connect(source_id: str, target_id: str, relationship: str):
    """Create a relationship between two memories"""
    return brain.connect(source_id, target_id, relationship)
```

### Real Example: Agent Fixing a Bug

```mermaid
flowchart TB
    subgraph agent["🤖 AI Agent Workflow"]
        Start["User: Fix auth bug in Project X"]
        
        Start --> Think["brain_think('auth bug', project='x')"]
        Think --> Context["📦 Receives Context:<br/>• JWT uses RS256<br/>• Config in jwt.config<br/>• Clock drift caused expiry"]
        
        Context --> Analyze["Agent analyzes with context"]
        Analyze --> Fix["Agent fixes the code"]
        
        Fix --> Remember["brain_remember(<br/>'Fixed clock drift by adding tolerance',<br/>project='x', feature='auth', type='fix')"]
        
        Remember --> Done["✅ Bug fixed + Memory updated"]
    end
    
    style Start fill:#e3f2fd
    style Context fill:#fff3e0
    style Done fill:#c8e6c9
```

### Agent Behavior Pattern

| Step | Agent Action | Memory Tool |
|------|--------------|-------------|
| 1 | Receives task | - |
| 2 | Needs context | `brain_think(query, project)` |
| 3 | Gets relevant memories | - |
| 4 | Does the work | - |
| 5 | Stores what it learned | `brain_remember(...)` |
| 6 | Connects to existing knowledge | `brain_connect(...)` |

---

## 🔑 Auto-Memory: How AI Stores Automatically

```mermaid
flowchart TB
    subgraph triggers["📍 Memory Triggers"]
        T1["Task Complete"]
        T2["Bug Fixed"]
        T3["Decision Made"]
        T4["Error Encountered"]
        T5["New Pattern Learned"]
    end
    
    subgraph agent["🤖 AI Agent (Cursor/Antigravity)"]
        Detect["Detect Trigger"]
        Extract["Extract Key Info"]
        Store["brain_remember()"]
    end
    
    T1 & T2 & T3 & T4 & T5 --> Detect
    Detect --> Extract
    Extract --> Store
    
    style Store fill:#c8e6c9
```

### Strategy 1: Prompt Instructions (Simplest)

Add to AI agent's system prompt:

```markdown
## Memory Protocol

After completing any significant action, store what you learned:

1. **When you fix a bug** → Remember the cause and solution
2. **When you make a decision** → Remember the reasoning
3. **When you encounter an error** → Remember what went wrong
4. **When you learn something new** → Remember the insight

Use: brain_remember(content, project, feature, type)
```

### Strategy 2: Workflow Hooks (For Cursor/Antigravity)

Create `.agent/workflows/memory.md`:

```yaml
---
description: Auto-store memories after tasks
---
# After completing any task:
1. Summarize what was accomplished
2. Call brain_remember with:
   - content: What you learned/did
   - project: Current project name
   - feature: Feature you worked on
   - type: decision/fix/cause/detail
```

### Strategy 3: Event-Based (Most Automatic)

```mermaid
sequenceDiagram
    participant Agent
    participant EventHook
    participant Memory
    
    Agent->>Agent: Completes task
    Agent->>EventHook: on_task_complete(summary)
    EventHook->>EventHook: Extract memories
    EventHook->>Memory: brain_remember(...)
    
    Agent->>Agent: Fixes bug
    Agent->>EventHook: on_bug_fixed(cause, solution)
    EventHook->>Memory: brain_remember(..., type="fix")
```

### What Gets Auto-Stored

| Event | Memory Type | Content Template |
|-------|-------------|-----------------|
| Bug fixed | `fix` | "Fixed {issue} by {solution}" |
| Decision made | `decision` | "Chose {option} because {reason}" |
| Error found | `cause` | "{error} caused by {root_cause}" |
| Pattern learned | `detail` | "{pattern} works for {use_case}" |
| File changed | `detail` | "Modified {file} to {change}" |

---

## Implementation Phases

### Phase 1: Core ✅
- [x] Hierarchical structure
- [x] Database
- [x] Core API

### Phase 3: AI Integration ✅  
- [x] MCP server
- [x] CLI

### Phase 4: Auto-Memory (Next)
- [ ] Agent prompt template
- [ ] Workflow hooks for Cursor/Antigravity
- [ ] Event detection rules
