"""
File Operations Microservice - FastAPI
Handles file read, write, and directory operations
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import aiofiles
from pathlib import Path

app = FastAPI(title="File Operations Microservice", version="1.0.0")

# Base directory for file operations (can be configured)
BASE_DIR = os.getenv("FILE_BASE_DIR", os.getcwd())


class FileReadRequest(BaseModel):
    file_path: str


class FileWriteRequest(BaseModel):
    file_path: str
    content: str
    mode: str = "w"  # 'w' for write, 'a' for append


class FileReadResponse(BaseModel):
    success: bool
    content: Optional[str] = None
    file_path: str
    message: str
    file_size: Optional[int] = None


class FileWriteResponse(BaseModel):
    success: bool
    file_path: str
    message: str
    bytes_written: Optional[int] = None


class DirectoryListResponse(BaseModel):
    success: bool
    path: str
    files: List[str] = []
    directories: List[str] = []
    message: str


def validate_path(file_path: str) -> str:
    """Validate and sanitize file path"""
    # Resolve relative paths
    full_path = os.path.join(BASE_DIR, file_path.lstrip("/"))
    full_path = os.path.normpath(full_path)
    
    # Security check - ensure path is within BASE_DIR
    if not full_path.startswith(os.path.abspath(BASE_DIR)):
        raise HTTPException(status_code=403, detail="Access denied: Path outside base directory")
    
    return full_path


@app.get("/")
async def root():
    return {
        "service": "File Operations Microservice",
        "status": "running",
        "base_directory": BASE_DIR,
        "endpoints": ["/read", "/write", "/list", "/health"]
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "file_ops",
        "base_dir": BASE_DIR
    }


@app.post("/read", response_model=FileReadResponse)
async def read_file(request: FileReadRequest):
    """
    Read file contents
    """
    try:
        file_path = validate_path(request.file_path)
        
        if not os.path.exists(file_path):
            return FileReadResponse(
                success=False,
                file_path=request.file_path,
                message=f"File not found: {file_path}"
            )
        
        if not os.path.isfile(file_path):
            return FileReadResponse(
                success=False,
                file_path=request.file_path,
                message=f"Path is not a file: {file_path}"
            )
        
        async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
            content = await f.read()
            file_size = os.path.getsize(file_path)
        
        return FileReadResponse(
            success=True,
            content=content,
            file_path=request.file_path,
            message="File read successfully",
            file_size=file_size
        )
    except PermissionError:
        return FileReadResponse(
            success=False,
            file_path=request.file_path,
            message="Permission denied"
        )
    except Exception as e:
        return FileReadResponse(
            success=False,
            file_path=request.file_path,
            message=f"Error reading file: {str(e)}"
        )


@app.post("/write", response_model=FileWriteResponse)
async def write_file(request: FileWriteRequest):
    """
    Write content to file
    mode: 'w' for write (overwrite), 'a' for append
    """
    try:
        file_path = validate_path(request.file_path)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Write file
        async with aiofiles.open(file_path, request.mode, encoding='utf-8') as f:
            bytes_written = await f.write(request.content)
        
        return FileWriteResponse(
            success=True,
            file_path=request.file_path,
            message="File written successfully",
            bytes_written=bytes_written
        )
    except PermissionError:
        return FileWriteResponse(
            success=False,
            file_path=request.file_path,
            message="Permission denied"
        )
    except Exception as e:
        return FileWriteResponse(
            success=False,
            file_path=request.file_path,
            message=f"Error writing file: {str(e)}"
        )


@app.get("/list", response_model=DirectoryListResponse)
async def list_directory(path: str = "."):
    """
    List files and directories in a path
    """
    try:
        dir_path = validate_path(path)
        
        if not os.path.exists(dir_path):
            return DirectoryListResponse(
                success=False,
                path=path,
                message=f"Directory not found: {dir_path}"
            )
        
        if not os.path.isdir(dir_path):
            return DirectoryListResponse(
                success=False,
                path=path,
                message=f"Path is not a directory: {dir_path}"
            )
        
        files = []
        directories = []
        
        for item in os.listdir(dir_path):
            item_path = os.path.join(dir_path, item)
            if os.path.isfile(item_path):
                files.append(item)
            elif os.path.isdir(item_path):
                directories.append(item)
        
        return DirectoryListResponse(
            success=True,
            path=path,
            files=sorted(files),
            directories=sorted(directories),
            message=f"Found {len(files)} files and {len(directories)} directories"
        )
    except PermissionError:
        return DirectoryListResponse(
            success=False,
            path=path,
            message="Permission denied"
        )
    except Exception as e:
        return DirectoryListResponse(
            success=False,
            path=path,
            message=f"Error listing directory: {str(e)}"
        )


@app.get("/exists")
async def check_file_exists(file_path: str):
    """Check if file or directory exists"""
    try:
        path = validate_path(file_path)
        exists = os.path.exists(path)
        is_file = os.path.isfile(path) if exists else False
        is_dir = os.path.isdir(path) if exists else False
        
        return {
            "success": True,
            "file_path": file_path,
            "exists": exists,
            "is_file": is_file,
            "is_dir": is_dir
        }
    except Exception as e:
        return {
            "success": False,
            "file_path": file_path,
            "exists": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)

