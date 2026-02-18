"""
API Integration Microservice - FastAPI
Handles external API integrations (Weather, News, etc.)
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv
import httpx
import asyncio

load_dotenv()

app = FastAPI(title="API Integration Microservice", version="1.0.0")

# API Keys
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")


class WeatherResponse(BaseModel):
    success: bool
    city: str
    temperature: Optional[float] = None
    description: Optional[str] = None
    humidity: Optional[float] = None
    wind_speed: Optional[float] = None
    message: str


class NewsResponse(BaseModel):
    success: bool
    topic: str
    articles: List[Dict[str, Any]] = []
    message: str


@app.get("/")
async def root():
    return {
        "service": "API Integration Microservice",
        "status": "running",
        "endpoints": ["/weather/{city}", "/news/{topic}", "/health"]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "api_integration"}


@app.get("/weather/{city}", response_model=WeatherResponse)
async def get_weather(city: str):
    """
    Get weather information for a city
    Uses OpenWeatherMap API (free tier available)
    """
    if not WEATHER_API_KEY:
        # Return mock data if API key not configured
        return WeatherResponse(
            success=True,
            city=city,
            temperature=25.5,
            description="Sunny",
            humidity=60.0,
            wind_speed=10.5,
            message="Mock data (configure WEATHER_API_KEY for real data)"
        )
    
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": WEATHER_API_KEY,
            "units": "metric"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            return WeatherResponse(
                success=True,
                city=data.get("name", city),
                temperature=data["main"]["temp"],
                description=data["weather"][0]["description"],
                humidity=data["main"]["humidity"],
                wind_speed=data["wind"]["speed"],
                message="Weather data retrieved successfully"
            )
    except httpx.HTTPStatusError as e:
        return WeatherResponse(
            success=False,
            city=city,
            message=f"API error: {e.response.status_code}"
        )
    except Exception as e:
        return WeatherResponse(
            success=False,
            city=city,
            message=f"Error: {str(e)}"
        )


@app.get("/news/{topic}", response_model=NewsResponse)
async def get_news(topic: str, limit: int = 5):
    """
    Get news articles for a topic
    Uses NewsAPI (free tier available)
    """
    if not NEWS_API_KEY:
        # Return mock data if API key not configured
        mock_articles = [
            {
                "title": f"Latest news about {topic}",
                "description": f"This is a sample article about {topic}",
                "url": "https://example.com/article1",
                "publishedAt": "2024-01-01T00:00:00Z"
            },
            {
                "title": f"Breaking: {topic} update",
                "description": f"Important update regarding {topic}",
                "url": "https://example.com/article2",
                "publishedAt": "2024-01-01T01:00:00Z"
            }
        ]
        return NewsResponse(
            success=True,
            topic=topic,
            articles=mock_articles[:limit],
            message="Mock data (configure NEWS_API_KEY for real data)"
        )
    
    try:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": topic,
            "apiKey": NEWS_API_KEY,
            "pageSize": limit,
            "sortBy": "publishedAt"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            articles = [
                {
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "publishedAt": article.get("publishedAt", ""),
                    "source": article.get("source", {}).get("name", "")
                }
                for article in data.get("articles", [])[:limit]
            ]
            
            return NewsResponse(
                success=True,
                topic=topic,
                articles=articles,
                message=f"Retrieved {len(articles)} articles"
            )
    except httpx.HTTPStatusError as e:
        return NewsResponse(
            success=False,
            topic=topic,
            articles=[],
            message=f"API error: {e.response.status_code}"
        )
    except Exception as e:
        return NewsResponse(
            success=False,
            topic=topic,
            articles=[],
            message=f"Error: {str(e)}"
        )


@app.get("/search/{query}")
async def search(query: str):
    """
    General search endpoint
    Can be extended for Google Search, Bing, etc.
    """
    return {
        "success": True,
        "query": query,
        "message": "Search functionality - can be extended with search APIs",
        "results": []
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

