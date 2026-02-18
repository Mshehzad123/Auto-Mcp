"""
Database Microservice - FastAPI
Handles all database operations
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

app = FastAPI(title="Database Microservice", version="1.0.0")

# Database Configuration - Support for PostgreSQL
DB_TYPE = os.getenv("DB_TYPE", "postgresql")  # postgresql or mysql
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "plane_production")

# PostgreSQL Configuration
DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "database": DB_NAME,
    "sslmode": "disable"  # Disable SSL for localhost connections
}


class QueryRequest(BaseModel):
    query: str
    database: Optional[str] = None


class QueryResponse(BaseModel):
    success: bool
    data: Optional[List[Dict[str, Any]]] = None
    message: str
    row_count: Optional[int] = None


def get_connection():
    """Create database connection - PostgreSQL"""
    try:
        # Add connection parameters for PostgreSQL
        conn_params = DB_CONFIG.copy()
        # Ensure port is integer
        conn_params["port"] = int(conn_params["port"])
        connection = psycopg2.connect(**conn_params)
        return connection
    except psycopg2.OperationalError as e:
        error_msg = str(e)
        if "port" in error_msg.lower() or "3306" in error_msg:
            raise HTTPException(
                status_code=500, 
                detail=f"Database connection failed: Check DB_PORT in .env file. Should be 5432 for PostgreSQL, not 3306. Error: {error_msg}"
            )
        raise HTTPException(status_code=500, detail=f"Database connection failed: {error_msg}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")


@app.get("/")
async def root():
    return {
        "service": "Database Microservice",
        "status": "running",
        "endpoints": ["/query", "/tables", "/health"]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        conn = get_connection()
        conn.close()
        return {"status": "healthy", "service": "database"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


@app.post("/query", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    """
    Execute SQL query
    Supports SELECT, INSERT, UPDATE, DELETE
    """
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor(cursor_factory=RealDictCursor)
        
        # Use specified database if provided (PostgreSQL uses different syntax)
        if request.database:
            # For PostgreSQL, we need to reconnect to different database
            # For now, just execute the query in current database
            pass
        
        # Execute query
        cursor.execute(request.query)
        
        # Check if query returns data (SELECT) or modifies data (INSERT/UPDATE/DELETE)
        if request.query.strip().upper().startswith('SELECT'):
            results = cursor.fetchall()
            # Convert RealDictRow to dict
            results = [dict(row) for row in results]
            connection.commit()
            return QueryResponse(
                success=True,
                data=results,
                message="Query executed successfully",
                row_count=len(results)
            )
        else:
            # For INSERT, UPDATE, DELETE
            connection.commit()
            affected_rows = cursor.rowcount
            return QueryResponse(
                success=True,
                data=None,
                message=f"Query executed successfully. {affected_rows} rows affected.",
                row_count=affected_rows
            )
            
    except psycopg2.Error as e:
        if connection:
            connection.rollback()
        return QueryResponse(
            success=False,
            data=None,
            message=f"Database error: {str(e)}",
            row_count=None
        )
    except Exception as e:
        if connection:
            connection.rollback()
        return QueryResponse(
            success=False,
            data=None,
            message=f"Error: {str(e)}",
            row_count=None
        )
    finally:
        if connection:
            connection.close()


@app.get("/tables")
async def list_tables(database: Optional[str] = None):
    """List all tables in database - PostgreSQL"""
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        # PostgreSQL query to list tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name
        """)
        tables = [row[0] for row in cursor.fetchall()]
        
        return {
            "success": True,
            "tables": tables,
            "count": len(tables)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing tables: {str(e)}")
    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

