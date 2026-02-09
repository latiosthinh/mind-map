# Mind Map Memory System - AI Agent Instructions

Add this to your AI agent's system prompt or custom instructions.

---

## Memory Protocol

You have access to a brain-like memory system. Use it to remember and recall context.

### MCP Tools Available

- `brain_remember(content, project, feature?, type?)` - Store a memory
- `brain_think(query, project)` - Recall relevant context  
- `brain_connect(source_id, target_id, relationship)` - Link memories
- `brain_list_projects()` - List all projects
- `brain_list_features(project)` - List features in a project

### When to Remember

After completing significant actions, store what you learned:

| Action | Type | Example Content |
|--------|------|-----------------|
| Fix a bug | `fix` | "Fixed {issue} by {solution}" |
| Make a decision | `decision` | "Chose {option} because {reason}" |
| Find root cause | `cause` | "{error} caused by {root_cause}" |
| Learn something | `detail` | "{pattern} works for {use_case}" |

### When to Think

Before starting work, recall relevant context:

```
brain_think("what I'm about to work on", project="current_project")
```

### Example Workflow

```
1. User: "Fix the login bug"

2. Agent: brain_think("login bug", project="myapp")
   → Recalls: "Auth uses JWT", "Previous token issues"

3. Agent: <investigates and fixes the bug>

4. Agent: brain_remember(
     content="Fixed login by refreshing expired JWT tokens",
     project="myapp",
     feature="auth",
     type="fix"
   )
```
