# D:\OASIS\Weather-App\weather_api.py
import requests


class WeatherAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key.strip() if api_key else ""
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

    def fetch_weather(self, query: str) -> dict:
        cleaned_query = query.strip()

        if not cleaned_query:
            return {"success": False, "error": "Query string cannot be empty."}

        if not self.api_key or self.api_key == "YOUR_OPENWEATHERMAP_API_KEY":
            return {"success": False, "error": "API Key missing or default in config.py"}

        params = {
            "appid": self.api_key,
            "units": "metric"
        }

        # Auto-append country code for Indian PIN codes if digits-only
        if cleaned_query.isdigit():
            params["zip"] = f"{cleaned_query},IN"
        elif "," in cleaned_query and cleaned_query.split(",")[0].strip().isdigit():
            params["zip"] = cleaned_query
        else:
            params["q"] = cleaned_query

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()

            if response.status_code == 200:
                return {
                    "success": True,
                    "city": data.get("name", "Unknown Location"),
                    "country": data.get("sys", {}).get("country", ""),
                    "temp": round(data["main"]["temp"], 1),
                    "feels_like": round(data["main"]["feels_like"], 1),
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"].title(),
                    "wind_speed": data["wind"]["speed"]
                }
            elif response.status_code == 401:
                return {"success": False, "error": "Invalid API Key. Please verify in config.py."}
            elif response.status_code == 404:
                return {"success": False, "error": f"Location '{query}' not found."}
            else:
                return {"success": False, "error": data.get("message", "API request failed.")}

        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Network error: {str(e)}"}


def fetch_weather(query: str, api_key: str = None) -> dict:
    if not api_key:
        try:
            from config import API_KEY
            api_key = API_KEY
        except ImportError:
            api_key = ""

    client = WeatherAPI(api_key)
    return client.fetch_weather(query)