import requests
from typing import Dict, Optional
import config


class WeatherAPI:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

    def get_weather(self, city: str) -> Dict:
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }

            response = requests.get(self.base_url, params=params)
            response.raise_for_status()

            data = response.json()

            return {
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "description": data["weather"][0]["description"],
                "wind_speed": data["wind"]["speed"],
                "status": "success"
            }

        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "message": f"Failed to fetch weather data: {str(e)}"
            }

    def format_weather_response(self, weather_data: Dict) -> str:
        if weather_data.get("status") == "error":
            return weather_data.get("message", "Unknown error")

        return (
            f"Weather in {weather_data['city']}, {weather_data['country']}:\n"
            f"Temperature: {weather_data['temperature']}°C (feels like {weather_data['feels_like']}°C)\n"
            f"Conditions: {weather_data['description']}\n"
            f"Humidity: {weather_data['humidity']}%\n"
            f"Wind Speed: {weather_data['wind_speed']} m/s"
        )
