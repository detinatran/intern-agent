import os
import requests

WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "f6c488309ebf49eeb0941626252611")


def test_current_weather(loc: str = "Hanoi"):
    url = "http://api.weatherapi.com/v1/current.json"
    params = {"key": WEATHER_API_KEY, "q": loc, "aqi": "no"}
    try:
        r = requests.get(url, params=params, timeout=10)
        print("status:", r.status_code)
        print("body:", r.text[:1000])
    except Exception as e:
        print("Request failed:", e)


if __name__ == '__main__':
    test_current_weather("Hanoi")
