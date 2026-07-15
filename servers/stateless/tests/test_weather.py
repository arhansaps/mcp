import httpx
import pytest
import respx

from stateless_server.tools.weather import (
    FORECAST_URL,
    GEOCODING_URL,
    WeatherLookupError,
    get_weather,
)


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_happy_path():
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(
            200,
            json={"results": [{"name": "London", "latitude": 51.5, "longitude": -0.11}]},
        )
    )
    respx.get(FORECAST_URL).mock(
        return_value=httpx.Response(
            200,
            json={"current_weather": {"temperature": 18.5, "weathercode": 2}},
        )
    )

    result = await get_weather("London")

    assert "London" in result
    assert "18.5" in result
    assert "partly cloudy" in result


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_no_geocode_match():
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json={"results": []}))

    result = await get_weather("Nowhereville")

    assert "No location found" in result


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_geocoding_failure_raises():
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(500))

    with pytest.raises(WeatherLookupError, match="geocoding lookup failed"):
        await get_weather("London")


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_forecast_failure_raises():
    respx.get(GEOCODING_URL).mock(
        return_value=httpx.Response(
            200,
            json={"results": [{"name": "London", "latitude": 51.5, "longitude": -0.11}]},
        )
    )
    respx.get(FORECAST_URL).mock(return_value=httpx.Response(503))

    with pytest.raises(WeatherLookupError, match="forecast lookup failed"):
        await get_weather("London")


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_timeout_raises():
    respx.get(GEOCODING_URL).mock(side_effect=httpx.TimeoutException("timed out"))

    with pytest.raises(WeatherLookupError, match="geocoding lookup failed"):
        await get_weather("London")
