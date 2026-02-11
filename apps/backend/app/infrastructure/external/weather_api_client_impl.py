from datetime import datetime

import httpx

from app.application.services.weather_api_client_interface import IWeatherAPIClient
from app.domain.models.weather import Weather


class WeatherAPIClientImpl(IWeatherAPIClient):
    def __init__(self, api_key: str = "dummy_key"):
        self.api_key = api_key
        self.base_url = "https://api.weatherapi.com/v1"

    async def get_current_weather(self, location: str) -> Weather:
        """Get current weather from external API"""
        async with httpx.AsyncClient():
            # In a real implementation, we would make an actual API call
            # For now, return dummy data
            return Weather(
                location=location,
                temperature=20.5,
                humidity=65.0,
                description="Partly cloudy",
                timestamp=datetime.now(),
            )

    async def search_weather(self, location: str, date: datetime = None) -> Weather:
        async with httpx.AsyncClient():
            # In a real implementation, we would make an actual API call
            # For now, return dummy data
            return Weather(
                location=location,
                temperature=22.0,
                humidity=60.0,
                description="Sunny",
                timestamp=date or datetime.now(),
            )
