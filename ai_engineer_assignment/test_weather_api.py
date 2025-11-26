import pytest
from unittest.mock import Mock, patch
from weather_api import WeatherAPI


class TestWeatherAPI:
    def setup_method(self):
        self.weather_api = WeatherAPI(api_key="test_key")

    @patch('weather_api.requests.get')
    def test_get_weather_success(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            "name": "London",
            "sys": {"country": "GB"},
            "main": {
                "temp": 15.5,
                "feels_like": 14.2,
                "humidity": 72
            },
            "weather": [{"description": "cloudy"}],
            "wind": {"speed": 5.5}
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = self.weather_api.get_weather("London")

        assert result["status"] == "success"
        assert result["city"] == "London"
        assert result["country"] == "GB"
        assert result["temperature"] == 15.5
        assert result["humidity"] == 72

    @patch('weather_api.requests.get')
    def test_get_weather_api_error(self, mock_get):
        mock_get.side_effect = Exception("API Error")

        result = self.weather_api.get_weather("InvalidCity")

        assert result["status"] == "error"
        assert "Failed to fetch weather data" in result["message"]

    def test_format_weather_response_success(self):
        weather_data = {
            "city": "Paris",
            "country": "FR",
            "temperature": 20.0,
            "feels_like": 19.5,
            "humidity": 65,
            "description": "sunny",
            "wind_speed": 3.5,
            "status": "success"
        }

        formatted = self.weather_api.format_weather_response(weather_data)

        assert "Paris" in formatted
        assert "20.0°C" in formatted
        assert "sunny" in formatted
        assert "65%" in formatted

    def test_format_weather_response_error(self):
        weather_data = {
            "status": "error",
            "message": "City not found"
        }

        formatted = self.weather_api.format_weather_response(weather_data)

        assert formatted == "City not found"
