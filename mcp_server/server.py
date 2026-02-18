"""
Main MCP Server
Connects to all microservices and exposes MCP tools
"""
import asyncio
import json
import sys
from typing import Any, Sequence
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Microservice URLs
SERVICES = {
    "database": "http://localhost:8001",
    "api_integration": "http://localhost:8002",
    "file_ops": "http://localhost:8003"
}

# Create MCP server instance
server = Server("auto-mcp-server")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools"""
    return [
        Tool(
            name="database_query",
            description="Execute SQL query on database. Supports SELECT, INSERT, UPDATE, DELETE.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "SQL query to execute"
                    },
                    "database": {
                        "type": "string",
                        "description": "Optional database name"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_weather",
            description="Get weather information for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name"
                    }
                },
                "required": ["city"]
            }
        ),
        Tool(
            name="get_news",
            description="Get news articles for a topic",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "News topic to search"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of articles (default: 5)",
                        "default": 5
                    }
                },
                "required": ["topic"]
            }
        ),
        Tool(
            name="read_file",
            description="Read contents of a file",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to file (relative to base directory)"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="write_file",
            description="Write content to a file",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to file"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write"
                    },
                    "mode": {
                        "type": "string",
                        "description": "Write mode: 'w' for write, 'a' for append",
                        "default": "w"
                    }
                },
                "required": ["file_path", "content"]
            }
        ),
        Tool(
            name="list_files",
            description="List files and directories in a path",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Directory path (default: current directory)",
                        "default": "."
                    }
                }
            }
        ),
        Tool(
            name="list_tables",
            description="List all tables in database",
            inputSchema={
                "type": "object",
                "properties": {
                    "database": {
                        "type": "string",
                        "description": "Optional database name"
                    }
                }
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> Sequence[TextContent]:
    """Handle tool calls and route to appropriate microservice"""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if name == "database_query":
                # Call database microservice
                response = await client.post(
                    f"{SERVICES['database']}/query",
                    json={
                        "query": arguments.get("query"),
                        "database": arguments.get("database")
                    }
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "get_weather":
                # Call API integration microservice
                city = arguments.get("city")
                response = await client.get(f"{SERVICES['api_integration']}/weather/{city}")
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "get_news":
                # Call API integration microservice
                topic = arguments.get("topic")
                limit = arguments.get("limit", 5)
                response = await client.get(
                    f"{SERVICES['api_integration']}/news/{topic}",
                    params={"limit": limit}
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "read_file":
                # Call file operations microservice
                response = await client.post(
                    f"{SERVICES['file_ops']}/read",
                    json={"file_path": arguments.get("file_path")}
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "write_file":
                # Call file operations microservice
                response = await client.post(
                    f"{SERVICES['file_ops']}/write",
                    json={
                        "file_path": arguments.get("file_path"),
                        "content": arguments.get("content"),
                        "mode": arguments.get("mode", "w")
                    }
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "list_files":
                # Call file operations microservice
                path = arguments.get("path", ".")
                response = await client.get(
                    f"{SERVICES['file_ops']}/list",
                    params={"path": path}
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            elif name == "list_tables":
                # Call database microservice
                database = arguments.get("database")
                params = {"database": database} if database else {}
                response = await client.get(
                    f"{SERVICES['database']}/tables",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            else:
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": f"Unknown tool: {name}"}, indent=2)
                )]
        
        except httpx.ConnectError:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": f"Could not connect to microservice. Make sure services are running.",
                    "tool": name
                }, indent=2)
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "error": str(e),
                    "tool": name
                }, indent=2)
            )]


async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

