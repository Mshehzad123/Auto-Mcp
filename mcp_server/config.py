"""
Configuration for MCP Server
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Microservice URLs
SERVICES = {
    "database": os.getenv("DB_SERVICE_URL", "http://localhost:8001"),
    "api_integration": os.getenv("API_SERVICE_URL", "http://localhost:8002"),
    "file_ops": os.getenv("FILE_SERVICE_URL", "http://localhost:8003")
}

# Timeout settings
REQUEST_TIMEOUT = 30.0

# Server settings
SERVER_NAME = "auto-mcp-server"
SERVER_VERSION = "1.0.0"

