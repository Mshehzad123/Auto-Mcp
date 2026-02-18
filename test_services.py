"""
Test script to verify all microservices are running
"""
import asyncio
import httpx
import json

SERVICES = {
    "Database": "http://localhost:8001",
    "API Integration": "http://localhost:8002",
    "File Operations": "http://localhost:8003"
}


async def test_service(name: str, url: str):
    """Test if a service is running"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{url}/health")
            if response.status_code == 200:
                print(f"✅ {name} Service: Running")
                return True
            else:
                print(f"❌ {name} Service: Error (Status {response.status_code})")
                return False
    except httpx.ConnectError:
        print(f"❌ {name} Service: Not running (Connection refused)")
        return False
    except Exception as e:
        print(f"❌ {name} Service: Error - {str(e)}")
        return False


async def test_endpoints():
    """Test specific endpoints"""
    print("\n" + "="*50)
    print("Testing Endpoints")
    print("="*50)
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        # Test API Integration - Weather (mock data)
        try:
            response = await client.get("http://localhost:8002/weather/London")
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ Weather API: Working")
                print(f"   City: {data.get('city')}, Temp: {data.get('temperature')}°C")
        except Exception as e:
            print(f"❌ Weather API: {str(e)}")
        
        # Test File Operations - List
        try:
            response = await client.get("http://localhost:8003/list?path=.")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ File Operations: Working")
                print(f"   Found {len(data.get('files', []))} files")
        except Exception as e:
            print(f"❌ File Operations: {str(e)}")
        
        # Test Database - Tables (may fail if no DB connection)
        try:
            response = await client.get("http://localhost:8001/tables")
            if response.status_code == 200:
                print(f"✅ Database Service: Working")
            else:
                print(f"⚠️  Database Service: Running but may need DB connection")
        except Exception as e:
            print(f"⚠️  Database Service: {str(e)}")


async def main():
    print("="*50)
    print("Auto MCP - Service Health Check")
    print("="*50)
    print()
    
    results = []
    for name, url in SERVICES.items():
        result = await test_service(name, url)
        results.append(result)
        await asyncio.sleep(0.5)
    
    print("\n" + "="*50)
    if all(results):
        print("✅ All services are running!")
        await test_endpoints()
    else:
        print("❌ Some services are not running.")
        print("\nMake sure to start all services:")
        print("1. Database Service: cd services/database && uvicorn main:app --port 8001")
        print("2. API Integration: cd services/api_integration && uvicorn main:app --port 8002")
        print("3. File Operations: cd services/file_ops && uvicorn main:app --port 8003")
        print("\nOr use: start_services.bat (Windows) or start_services.sh (Linux/Mac)")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    asyncio.run(main())

