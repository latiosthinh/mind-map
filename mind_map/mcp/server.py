"""
MCP Server for Mind Map - AI Agent Memory System.

This server exposes the BrainMemory as MCP tools that AI agents can use.
"""

import asyncio
import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mind_map.brain.memory import BrainMemory
from mind_map.db.schema import init_schema
from mind_map.db.connection import init_db, DatabaseConfig
from mind_map.core.types import NodeType, EdgeType


# Initialize the brain
config = DatabaseConfig.from_env()
init_db(config)
init_schema()
brain = BrainMemory()

# Create MCP server
server = Server("mind-map")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="brain_remember",
            description="Store a memory in the brain. Use this to save important context, decisions, findings, or fixes for a project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The content to remember (what you learned, decided, or discovered)"
                    },
                    "project": {
                        "type": "string",
                        "description": "Project ID this memory belongs to"
                    },
                    "feature": {
                        "type": "string",
                        "description": "Optional feature/module name within the project"
                    },
                    "file": {
                        "type": "string",
                        "description": "Optional file path this memory relates to"
                    },
                    "type": {
                        "type": "string",
                        "enum": ["detail", "decision", "cause", "effect", "fix"],
                        "description": "Type of memory: detail (default), decision, cause, effect, or fix"
                    }
                },
                "required": ["content", "project"]
            }
        ),
        Tool(
            name="brain_think",
            description="Think about a query - recall relevant memories for a project. Use this to get context before working on a task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What you want to think about / recall"
                    },
                    "project": {
                        "type": "string",
                        "description": "Project ID to scope the search to"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of top results to return (default: 5)",
                        "default": 5
                    }
                },
                "required": ["query", "project"]
            }
        ),
        Tool(
            name="brain_connect",
            description="Create a relationship between two memories. Use this to link related concepts, causes and effects, etc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_id": {
                        "type": "string",
                        "description": "Source memory ID"
                    },
                    "target_id": {
                        "type": "string",
                        "description": "Target memory ID"
                    },
                    "relationship": {
                        "type": "string",
                        "enum": ["caused_by", "leads_to", "relates_to", "fixed_by", "references"],
                        "description": "Type of relationship"
                    }
                },
                "required": ["source_id", "target_id", "relationship"]
            }
        ),
        Tool(
            name="brain_list_projects",
            description="List all projects in the brain memory.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="brain_list_features",
            description="List all features/modules within a project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "Project ID"
                    }
                },
                "required": ["project"]
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "brain_remember":
        node_type = NodeType(arguments.get("type", "detail"))
        memory_id = brain.remember(
            content=arguments["content"],
            project=arguments["project"],
            feature=arguments.get("feature"),
            file=arguments.get("file"),
            node_type=node_type,
        )
        return [TextContent(
            type="text",
            text=f"✅ Memory stored with ID: {memory_id}"
        )]
    
    elif name == "brain_think":
        thought = brain.think(
            query=arguments["query"],
            project=arguments["project"],
            top_k=arguments.get("top_k", 5),
        )
        
        if not thought.nodes:
            return [TextContent(
                type="text",
                text="No relevant memories found for this query."
            )]
        
        # Format the thought chain
        result_parts = [f"🧠 Thinking about: {thought.query}\n"]
        result_parts.append(f"📦 Found {len(thought.nodes)} relevant memories:\n")
        
        for i, node in enumerate(thought.nodes, 1):
            prefix = f"[{node.node_type.value}]"
            if node.feature:
                prefix += f" {node.feature}"
            if node.file_ref:
                prefix += f" ({node.file_ref})"
            result_parts.append(f"\n{i}. {prefix}\n   {node.content}\n   ID: {node.id}")
        
        return [TextContent(
            type="text",
            text="\n".join(result_parts)
        )]
    
    elif name == "brain_connect":
        edge_type = EdgeType(arguments["relationship"])
        brain.connect(
            source_id=arguments["source_id"],
            target_id=arguments["target_id"],
            relationship=edge_type,
        )
        return [TextContent(
            type="text",
            text=f"✅ Connected: {arguments['source_id'][:8]}... → {arguments['relationship']} → {arguments['target_id'][:8]}..."
        )]
    
    elif name == "brain_list_projects":
        projects = brain.list_projects()
        if not projects:
            return [TextContent(type="text", text="No projects found.")]
        return [TextContent(
            type="text",
            text=f"📋 Projects:\n" + "\n".join(f"  • {p}" for p in projects)
        )]
    
    elif name == "brain_list_features":
        features = brain.list_features(arguments["project"])
        if not features:
            return [TextContent(type="text", text=f"No features found in project '{arguments['project']}'.")]
        return [TextContent(
            type="text",
            text=f"📋 Features in {arguments['project']}:\n" + "\n".join(f"  • {f}" for f in features)
        )]
    
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
