import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
_TIMEOUT = 5.0

_WEATHER_CODES = {
    0: "clear sky",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "fog",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    71: "slight snow",
    80: "rain showers",
    95: "thunderstorm",
}


class WeatherLookupError(RuntimeError):
    """Raised when the upstream weather service can't be reached."""


async def get_weather(city: str) -> str:
    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        location = await _geocode(client, city)
        if location is None:
            return f"No location found matching {city!r}."

        name, lat, lon = location
        current = await _fetch_current_weather(client, lat, lon)
        return (
            f"Weather in {name}: {current['temperature']}°C, "
            f"{_describe_weather_code(current['weathercode'])}"
        )


async def _geocode(
    client: httpx.AsyncClient, city: str
) -> tuple[str, float, float] | None:
    try:
        response = await client.get(GEOCODING_URL, params={"name": city, "count": 1})
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise WeatherLookupError(f"geocoding lookup failed: {exc}") from exc

    results = response.json().get("results")
    if not results:
        return None

    top = results[0]
    return top["name"], top["latitude"], top["longitude"]


async def _fetch_current_weather(
    client: httpx.AsyncClient, lat: float, lon: float
) -> dict:
    try:
        response = await client.get(
            FORECAST_URL,
            params={"latitude": lat, "longitude": lon, "current_weather": "true"},
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise WeatherLookupError(f"forecast lookup failed: {exc}") from exc

    return response.json()["current_weather"]


def _describe_weather_code(code: int) -> str:
    return _WEATHER_CODES.get(code, f"weather code {code}")
