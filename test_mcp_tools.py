"""
Test MCP Tools via HTTP Wrapper
Yeh script MCP tools ko test karta hai
"""
import asyncio
import httpx
import json

MCP_WRAPPER_URL = "http://localhost:8004"


async def test_tool(tool_name: str, arguments: dict):
    """Test a specific MCP tool"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MCP_WRAPPER_URL}/call-tool",
                json={
                    "tool_name": tool_name,
                    "arguments": arguments
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ {tool_name}: Success")
                print(f"   Message: {result.get('message')}")
                print(f"   Result: {json.dumps(result.get('result'), indent=2)[:200]}...")
                return True
            else:
                print(f"\n❌ {tool_name}: Error")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
    except Exception as e:
        print(f"\n❌ {tool_name}: Exception - {str(e)}")
        return False


async def main():
    print("="*60)
    print("MCP Tools Test - HTTP Wrapper")
    print("="*60)
    print("\nTesting MCP tools...")
    print("\nMake sure:")
    print("  1. All microservices are running (8001, 8002, 8003)")
    print("  2. MCP HTTP Wrapper is running (8004)")
    print("\n" + "="*60)
    
    # Test 1: Get Weather
    print("\n1. Testing get_weather...")
    await test_tool("get_weather", {"city": "Karachi"})
    await asyncio.sleep(1)
    
    # Test 2: Get News
    print("\n2. Testing get_news...")
    await test_tool("get_news", {"topic": "technology", "limit": 3})
    await asyncio.sleep(1)
    
    # Test 3: List Files
    print("\n3. Testing list_files...")
    await test_tool("list_files", {"path": "."})
    await asyncio.sleep(1)
    
    # Test 4: List Tables (Database)
    print("\n4. Testing list_tables...")
    await test_tool("list_tables", {})
    await asyncio.sleep(1)
    
    # Test 5: Database Query (if database is connected)
    print("\n5. Testing database_query...")
    await test_tool("database_query", {
        "query": "SELECT version();"
    })
    
    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())

