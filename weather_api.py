from datetime import datetime
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10

# Mapping from Open-Meteo WMO weather codes to readable descriptions
WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather_condition(weather_code):
    """Convert an Open-Meteo WMO weather code into a readable condition."""
    return WMO_WEATHER_CODES.get(weather_code, f"Unknown ({weather_code})")


def get_city_coordinates(city_name):
    """Fetch latitude, longitude, and formatted name for a city."""
    cleaned_city = city_name.strip()
    if not cleaned_city:
        raise ValueError("Please enter a city name.")

    try:
        response = requests.get(
            GEOCODING_URL,
            params={"name": cleaned_city, "count": 1, "language": "en", "format": "json"},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.ConnectionError as exc:
        raise ConnectionError("No internet connection. Please check your network and try again.") from exc
    except requests.exceptions.Timeout as exc:
        raise TimeoutError("The request timed out. Please try again.") from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Failed to contact geocoding service: {exc}") from exc

    results = data.get("results")
    if not results:
        raise ValueError(f"City '{cleaned_city}' was not found. Please check the spelling.")

    place = results[0]
    name = place.get("name", cleaned_city)
    country_code = place.get("country_code", "")
    display_name = f"{name}, {country_code}" if country_code else name

    return display_name, place["latitude"], place["longitude"]


def fetch_current_weather(city_name):
    """Fetch current weather metrics for the given city from Open-Meteo."""
    display_name, latitude, longitude = get_city_coordinates(city_name)

    try:
        response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                "timezone": "auto",
            },
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.ConnectionError as exc:
        raise ConnectionError("No internet connection. Please check your network and try again.") from exc
    except requests.exceptions.Timeout as exc:
        raise TimeoutError("The weather request timed out. Please try again.") from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Failed to fetch weather data: {exc}") from exc

    current = data.get("current")
    if not current:
        raise RuntimeError("Weather data was unavailable in the API response.")

    return {
        "city": display_name,
        "temperature": round(float(current["temperature_2m"]), 1),
        "humidity": int(round(float(current["relative_humidity_2m"]))),
        "wind_speed": round(float(current["wind_speed_10m"]), 1),
        "weather_condition": get_weather_condition(current.get("weather_code")),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
