#!/bin/bash

echo "Starting Auto MCP Microservices..."
echo ""

# Start Database Service
echo "Starting Database Service on port 8001..."
cd services/database
uvicorn main:app --port 8001 &
DB_PID=$!
cd ../..

sleep 2

# Start API Integration Service
echo "Starting API Integration Service on port 8002..."
cd services/api_integration
uvicorn main:app --port 8002 &
API_PID=$!
cd ../..

sleep 2

# Start File Operations Service
echo "Starting File Operations Service on port 8003..."
cd services/file_ops
uvicorn main:app --port 8003 &
FILE_PID=$!
cd ../..

sleep 2

echo ""
echo "All services started!"
echo ""
echo "Services running on:"
echo "- Database: http://localhost:8001"
echo "- API Integration: http://localhost:8002"
echo "- File Operations: http://localhost:8003"
echo ""
echo "PIDs: DB=$DB_PID, API=$API_PID, FILE=$FILE_PID"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "kill $DB_PID $API_PID $FILE_PID; exit" INT TERM
wait

