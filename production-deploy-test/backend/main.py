from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os
from typing import Dict, Any, List
from pydantic import BaseModel

# Create FastAPI instance
app = FastAPI(
    title="Sample API",
    description="Simple Backend API for testing",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    service: str
    version: str

class SampleData(BaseModel):
    id: int
    name: str
    value: str

class SampleResponse(BaseModel):
    message: str
    timestamp: str
    data: List[SampleData]

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Sample API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "sample": "/api/sample",
            "docs": "/docs"
        }
    }

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="OK",
        timestamp=datetime.now().isoformat(),
        service="sample-backend",
        version="1.0.0"
    )

# Sample data endpoint
@app.get("/api/sample", response_model=SampleResponse)
async def get_sample_data():
    """
    シンプルなサンプルデータを返すエンドポイント
    """
    # Simple sample data
    sample_data = [
        SampleData(
            id=1,
            name="Sample 1",
            value="This is sample data 1"
        ),
        SampleData(
            id=2,
            name="Sample 2",
            value="This is sample data 2"
        ),
        SampleData(
            id=3,
            name="Sample 3",
            value="This is sample data 3"
        )
    ]
    
    return SampleResponse(
        message="Sample data retrieved successfully",
        timestamp=datetime.now().isoformat(),
        data=sample_data
    )

# Additional endpoints for testing
@app.get("/api/info")
async def get_api_info():
    """
    API情報を返すエンドポイント
    """
    return {
        "api_name": "Sample Backend API",
        "environment": os.getenv("ENVIRONMENT", "production"),
        "region": "ap-northeast-1",
        "current_time": datetime.now().isoformat()
    }

@app.post("/api/echo")
async def echo_data(data: Dict[str, Any]):
    """
    送信されたデータをそのまま返すエンドポイント（デバッグ用）
    """
    return {
        "received_at": datetime.now().isoformat(),
        "echo": data
    }

# Error handler
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {
        "error": "Not Found",
        "message": f"The requested path '{request.url.path}' was not found on this server.",
        "status_code": 404
    }

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {
        "error": "Internal Server Error",
        "message": "An internal error occurred. Please try again later.",
        "status_code": 500
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 