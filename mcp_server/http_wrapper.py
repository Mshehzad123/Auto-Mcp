"""
HTTP Wrapper for MCP Server
Yeh MCP server ko HTTP API ke through expose karta hai for testing
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import json
import httpx
import os

app = FastAPI(title="MCP Server HTTP Wrapper", version="1.0.0")

# Serve static files (UI)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/ui")
async def serve_ui():
    """Serve the web UI"""
    ui_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    return {"message": "UI not found"}

# Microservice URLs
SERVICES = {
    "database": "http://localhost:8001",
    "api_integration": "http://localhost:8002",
    "file_ops": "http://localhost:8003"
}


class ToolCallRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]


class ToolCallResponse(BaseModel):
    success: bool
    result: Any
    message: str


@app.get("/")
async def root():
    """Serve the web UI or redirect to /ui"""
    ui_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    # Fallback to API info if UI not found
    return await api_info()

@app.get("/api")
async def api_info():
    """List all available tools (API endpoint)"""
    tools = [
        {
            "name": "database_query",
            "description": "Execute SQL query on database",
            "parameters": {
                "query": "string (required)",
                "database": "string (optional)"
            }
        },
        {
            "name": "get_weather",
            "description": "Get weather information for a city",
            "parameters": {
                "city": "string (required)"
            }
        },
        {
            "name": "get_news",
            "description": "Get news articles for a topic",
            "parameters": {
                "topic": "string (required)",
                "limit": "integer (optional, default: 5)"
            }
        },
        {
            "name": "read_file",
            "description": "Read contents of a file",
            "parameters": {
                "file_path": "string (required)"
            }
        },
        {
            "name": "write_file",
            "description": "Write content to a file",
            "parameters": {
                "file_path": "string (required)",
                "content": "string (required)",
                "mode": "string (optional, 'w' or 'a')"
            }
        },
        {
            "name": "list_files",
            "description": "List files and directories",
            "parameters": {
                "path": "string (optional, default: '.')"
            }
        },
        {
            "name": "list_tables",
            "description": "List all tables in database",
            "parameters": {
                "database": "string (optional)"
            }
        }
    ]
    return {
        "service": "MCP Server HTTP Wrapper",
        "status": "running",
        "tools": tools,
        "endpoints": {
            "list_tools": "GET /tools",
            "call_tool": "POST /call-tool"
        }
    }


@app.get("/tools")
async def list_tools():
    """List all available MCP tools"""
    return {
        "tools": [
            "database_query",
            "get_weather",
            "get_news",
            "read_file",
            "write_file",
            "list_files",
            "list_tables"
        ]
    }


@app.post("/call-tool", response_model=ToolCallResponse)
async def call_tool(request: ToolCallRequest):
    """Call any MCP tool via HTTP"""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if request.tool_name == "database_query":
                # Call database microservice
                query = request.arguments.get("query")
                if not query:
                    raise HTTPException(status_code=400, detail="query parameter required")
                response = await client.post(
                    f"{SERVICES['database']}/query",
                    json={
                        "query": query,
                        "database": request.arguments.get("database")
                    }
                )
                response.raise_for_status()  # Raise exception for non-2xx status codes
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "Query executed")
                )
            
            elif request.tool_name == "get_weather":
                # Call API integration microservice
                city = request.arguments.get("city")
                if not city:
                    raise HTTPException(status_code=400, detail="City parameter required")
                response = await client.get(f"{SERVICES['api_integration']}/weather/{city}")
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "Weather data retrieved")
                )
            
            elif request.tool_name == "get_news":
                # Call API integration microservice
                topic = request.arguments.get("topic")
                if not topic:
                    raise HTTPException(status_code=400, detail="Topic parameter required")
                limit = request.arguments.get("limit", 5)
                response = await client.get(
                    f"{SERVICES['api_integration']}/news/{topic}",
                    params={"limit": limit}
                )
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "News retrieved")
                )
            
            elif request.tool_name == "read_file":
                # Call file operations microservice
                file_path = request.arguments.get("file_path")
                if not file_path:
                    raise HTTPException(status_code=400, detail="file_path parameter required")
                response = await client.post(
                    f"{SERVICES['file_ops']}/read",
                    json={"file_path": file_path}
                )
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "File read")
                )
            
            elif request.tool_name == "write_file":
                # Call file operations microservice
                file_path = request.arguments.get("file_path")
                content = request.arguments.get("content")
                if not file_path or not content:
                    raise HTTPException(status_code=400, detail="file_path and content required")
                response = await client.post(
                    f"{SERVICES['file_ops']}/write",
                    json={
                        "file_path": file_path,
                        "content": content,
                        "mode": request.arguments.get("mode", "w")
                    }
                )
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "File written")
                )
            
            elif request.tool_name == "list_files":
                # Call file operations microservice
                path = request.arguments.get("path", ".")
                response = await client.get(
                    f"{SERVICES['file_ops']}/list",
                    params={"path": path}
                )
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "Files listed")
                )
            
            elif request.tool_name == "list_tables":
                # Call database microservice
                database = request.arguments.get("database")
                params = {"database": database} if database else {}
                response = await client.get(
                    f"{SERVICES['database']}/tables",
                    params=params
                )
                response.raise_for_status()
                result = response.json()
                return ToolCallResponse(
                    success=result.get("success", True),
                    result=result,
                    message=result.get("message", "Tables listed")
                )
            
            else:
                raise HTTPException(
                    status_code=404,
                    detail=f"Unknown tool: {request.tool_name}"
                )
        
        except httpx.ConnectError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Microservice not available. Make sure all services are running. Error: {str(e)}"
            )
        except httpx.HTTPStatusError as e:
            # Handle HTTP error responses (4xx, 5xx)
            try:
                error_detail = e.response.json().get("detail", e.response.text)
            except:
                error_detail = e.response.text or str(e)
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"Microservice error ({e.response.status_code}): {error_detail}"
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Request error: {str(e)}"
            )
        except HTTPException:
            raise
        except Exception as e:
            import traceback
            error_msg = str(e) if str(e) else repr(e)
            raise HTTPException(
                status_code=500,
                detail=f"Error calling tool: {error_msg}"
            )


@app.get("/health")
async def health_check():
    """Health check - verify all microservices"""
    status = {
        "mcp_wrapper": "healthy",
        "microservices": {}
    }
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, url in SERVICES.items():
            try:
                response = await client.get(f"{url}/health")
                status["microservices"][name] = "healthy" if response.status_code == 200 else "unhealthy"
            except:
                status["microservices"][name] = "not_running"
    
    return status


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("MCP Server HTTP Wrapper")
    print("="*60)
    print("\n🌐 Web UI Available at: http://localhost:8004")
    print("\n📡 API Endpoints:")
    print("  GET  /              - Web UI")
    print("  GET  /api           - API info")
    print("  GET  /tools         - List tool names")
    print("  POST /call-tool     - Call any MCP tool")
    print("  GET  /health        - Check all services")
    print("\n💡 Open http://localhost:8004 in your browser!")
    print("\n" + "="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8004)

