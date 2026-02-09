"""
CLI for Mind Map - AI Agent Memory System.

Usage:
    python -m mind_map.cli remember "content" --project x --feature auth
    python -m mind_map.cli think "query" --project x
    python -m mind_map.cli list-projects
    python -m mind_map.cli list-features --project x
"""

import argparse
import sys

from mind_map.brain.memory import BrainMemory
from mind_map.db.schema import init_schema
from mind_map.db.connection import init_db, DatabaseConfig
from mind_map.core.types import NodeType, EdgeType


def main():
    parser = argparse.ArgumentParser(
        prog="mind-map",
        description="AI Agent Memory System - Brain-like hierarchical memory"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize the database")
    
    # Remember command
    remember_parser = subparsers.add_parser("remember", help="Store a memory")
    remember_parser.add_argument("content", help="Content to remember")
    remember_parser.add_argument("--project", "-p", required=True, help="Project ID")
    remember_parser.add_argument("--feature", "-f", help="Feature/module name")
    remember_parser.add_argument("--file", help="File reference")
    remember_parser.add_argument("--type", "-t", default="detail", 
                                  choices=["detail", "decision", "cause", "effect", "fix"],
                                  help="Type of memory")
    
    # Think command
    think_parser = subparsers.add_parser("think", help="Recall relevant memories")
    think_parser.add_argument("query", help="What to think about")
    think_parser.add_argument("--project", "-p", required=True, help="Project ID")
    think_parser.add_argument("--top-k", "-k", type=int, default=5, help="Number of results")
    
    # Connect command
    connect_parser = subparsers.add_parser("connect", help="Connect two memories")
    connect_parser.add_argument("source", help="Source memory ID")
    connect_parser.add_argument("target", help="Target memory ID")
    connect_parser.add_argument("--relationship", "-r", required=True,
                                 choices=["caused_by", "leads_to", "relates_to", "fixed_by", "references"],
                                 help="Relationship type")
    
    # List commands
    list_projects_parser = subparsers.add_parser("list-projects", help="List all projects")
    
    list_features_parser = subparsers.add_parser("list-features", help="List features in a project")
    list_features_parser.add_argument("--project", "-p", required=True, help="Project ID")
    
    # Serve command (MCP server)
    serve_parser = subparsers.add_parser("serve", help="Start MCP server")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Initialize database
    config = DatabaseConfig.from_env()
    init_db(config)
    
    if args.command == "init":
        init_schema()
        print("✅ Database initialized")
        return
    
    # Ensure schema exists for other commands
    init_schema()
    brain = BrainMemory()
    
    if args.command == "remember":
        node_type = NodeType(args.type)
        memory_id = brain.remember(
            content=args.content,
            project=args.project,
            feature=args.feature,
            file=args.file,
            node_type=node_type,
        )
        print(f"✅ Stored memory: {memory_id}")
    
    elif args.command == "think":
        thought = brain.think(
            query=args.query,
            project=args.project,
            top_k=args.top_k,
        )
        
        if not thought.nodes:
            print("No relevant memories found.")
            return
        
        print(f"🧠 Thinking about: {thought.query}")
        print(f"📦 Found {len(thought.nodes)} relevant memories:\n")
        
        for i, node in enumerate(thought.nodes, 1):
            prefix = f"[{node.node_type.value}]"
            if node.feature:
                prefix += f" {node.feature}"
            if node.file_ref:
                prefix += f" ({node.file_ref})"
            print(f"{i}. {prefix}")
            print(f"   {node.content}")
            print(f"   ID: {node.id}\n")
    
    elif args.command == "connect":
        edge_type = EdgeType(args.relationship)
        brain.connect(args.source, args.target, edge_type)
        print(f"✅ Connected: {args.source[:8]}... → {args.relationship} → {args.target[:8]}...")
    
    elif args.command == "list-projects":
        projects = brain.list_projects()
        if not projects:
            print("No projects found.")
            return
        print("📋 Projects:")
        for p in projects:
            print(f"  • {p}")
    
    elif args.command == "list-features":
        features = brain.list_features(args.project)
        if not features:
            print(f"No features found in project '{args.project}'.")
            return
        print(f"📋 Features in {args.project}:")
        for f in features:
            print(f"  • {f}")
    
    elif args.command == "serve":
        print("Starting MCP server...")
        import asyncio
        from mind_map.mcp.server import main as mcp_main
        asyncio.run(mcp_main())


if __name__ == "__main__":
    main()
