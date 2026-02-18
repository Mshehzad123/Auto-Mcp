# Auto MCP - Microservices Architecture

Yeh ek complete MCP (Model Context Protocol) implementation hai jo **microservices architecture** use karti hai.

## 🏗️ Architecture

```
auto-mcp/
├── mcp_server/          # Main MCP Server
├── services/
│   ├── database/        # Database Microservice
│   ├── api_integration/ # API Integration Microservice
│   └── file_ops/        # File Operations Microservice
└── requirements.txt
```

## 📋 Required Setup

### 1. Python Installation
- Python 3.10+ required
- Check: `python --version`

### 2. Virtual Environment (Recommended)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Variables
Create `.env` file:
```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=test_db

# API Keys (Optional)
WEATHER_API_KEY=your_weather_api_key
NEWS_API_KEY=your_news_api_key
```

## 🚀 Running Services

### Option 1: Run All Services Separately

**Terminal 1 - Database Service:**
```bash
cd services/database
uvicorn main:app --port 8001
```

**Terminal 2 - API Integration Service:**
```bash
cd services/api_integration
uvicorn main:app --port 8002
```

**Terminal 3 - File Operations Service:**
```bash
cd services/file_ops
uvicorn main:app --port 8003
```

**Terminal 4 - Main MCP Server:**
```bash
cd mcp_server
python server.py
```

### Option 2: Using Docker Compose
```bash
docker-compose up
```

## 📡 API Endpoints

### Database Service (Port 8001)
- `POST /query` - Execute SQL query
- `GET /tables` - List all tables

### API Integration Service (Port 8002)
- `GET /weather/{city}` - Get weather data
- `GET /news/{topic}` - Get news articles

### File Operations Service (Port 8003)
- `POST /read` - Read file
- `POST /write` - Write file
- `GET /list` - List directory

## 🎯 MCP Tools Available

1. **database_query** - Execute SQL queries
2. **get_weather** - Get weather information
3. **get_news** - Get news articles
4. **read_file** - Read file contents
5. **write_file** - Write to file
6. **list_files** - List directory contents

## 📝 Usage Example

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Connect to MCP server
async with stdio_client(StdioServerParameters(...)) as (read, write):
    async with ClientSession(read, write) as session:
        # Use tools
        result = await session.call_tool("database_query", {"query": "SELECT * FROM users"})
        print(result)
```

## 🔧 Configuration

Edit `mcp_server/config.py` to configure service URLs and settings.

