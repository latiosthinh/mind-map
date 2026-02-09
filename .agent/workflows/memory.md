---
description: Auto-store memories after completing tasks
---

# Memory Protocol

After completing ANY significant task, store what you learned using the `brain_remember` MCP tool.

## When to Store Memories

1. **After fixing a bug** → Store cause and solution
2. **After making a decision** → Store the reasoning
3. **After encountering an error** → Store what went wrong
4. **After learning something new** → Store the insight
5. **After modifying important files** → Store what changed

## How to Store

Use the `brain_remember` tool with:

```
brain_remember(
  content: "<what you learned/did>",
  project: "<current project name>",
  feature: "<feature/module worked on>",
  type: "fix" | "decision" | "cause" | "detail"
)
```

## Examples

### Bug Fix
```
brain_remember(
  content: "Fixed JWT expiry by adding 5-minute clock tolerance",
  project: "project_x",
  feature: "auth",
  type: "fix"
)
```

### Decision
```
brain_remember(
  content: "Chose PostgreSQL over MongoDB for better relational queries",
  project: "project_x",
  feature: "database",
  type: "decision"
)
```

### Error Found
```
brain_remember(
  content: "Clock drift caused JWT tokens to expire early",
  project: "project_x",
  feature: "auth",
  type: "cause"
)
```

## Before Starting Work

Always call `brain_think` first to recall relevant context:

```
brain_think(
  query: "<what you're about to work on>",
  project: "<project name>"
)
```
